/*
 * ESP-Matter integration (ESP-Matter 1.6.0~1 managed component, legacy data model).
 *
 * Threading rule: the data model is only touched on the Matter thread.
 * Publishing from the application task goes through
 * SystemLayer().ScheduleLambda(), as in the ESP-Matter "sensors" example;
 * commissioning-window and status work goes through PlatformMgr().ScheduleWork().
 */
#include "matter_bridge.h"

#include <atomic>
#include <cstring>

#include <cstdio>

#include <esp_log.h>
#include <esp_mac.h>
#include <esp_matter.h>
#include <esp_matter_core.h>
#include <esp_matter_providers.h>
#include <esp_system.h>
#include <nvs_flash.h>

#include <app/ConcreteClusterPath.h>
#include <app/clusters/power-source-server/power-source-server.h>
#include <app/clusters/relative-humidity-measurement-server/RelativeHumidityMeasurementCluster.h>
#include <app/clusters/temperature-measurement-server/TemperatureMeasurementCluster.h>
#include <data_model_provider/esp_matter_data_model_provider.h>
#include <app/server/CommissioningWindowManager.h>
#include <app/server/Server.h>
#include <platform/CHIPDeviceLayer.h>
#if CHIP_DEVICE_CONFIG_ENABLE_DEVICE_INSTANCE_INFO_PROVIDER
#include <platform/ESP32/ESP32FactoryDataProvider.h>
#else
#include <platform/ESP32/ESP32Config.h>
#include <platform/internal/GenericDeviceInstanceInfoProvider.h>
#endif

#if CHIP_DEVICE_CONFIG_ENABLE_THREAD
#include <esp_openthread.h>
#include <esp_openthread_types.h>
#include <openthread/platform/radio.h>
#include <platform/ESP32/OpenthreadLauncher.h>
#include <platform/ThreadStackManager.h>
#endif

static const char *TAG = "matter_bridge";

using namespace esp_matter;
using namespace chip::app::Clusters;
using chip::DeviceLayer::ChipDeviceEvent;

namespace {

mb_config_t s_cfg;
std::atomic<uint8_t> s_fabric_count{0};
std::atomic<bool> s_window_open{false};
std::atomic<bool> s_thread_attached{false};
std::atomic<bool> s_server_ready{false};
std::atomic<int8_t> s_tx_power{0};
std::atomic<bool> s_started{false};         /* esp_matter::start() succeeded: the event loop runs */
std::atomic<bool> s_ble_released{false};    /* BLE memory given back to the heap: no BLE until restart */

/* ---- Basic Information: VendorName, ProductName, SerialNumber --------------
 * Installed through CONFIG_CUSTOM_DEVICE_INSTANCE_INFO_PROVIDER. Only these
 * three fields are replaced; every other field (VendorID, ProductID, hardware
 * version, manufacturing date, rotating-ID unique ID, ...) comes from the
 * provider that esp_matter would otherwise use: the generic one (NVS / build
 * defaults) or, in the prod profile, the factory partition.
 * SerialNumber = the chip's factory base MAC (eFuse) as 12 upper-case hex
 * digits, e.g. "404CCA123456"; esptool prints it as "BASE MAC". */
#if CHIP_DEVICE_CONFIG_ENABLE_DEVICE_INSTANCE_INFO_PROVIDER
using InstanceInfoBase = chip::DeviceLayer::ESP32FactoryDataProvider;
#else
using InstanceInfoBase =
    chip::DeviceLayer::Internal::GenericDeviceInstanceInfoProvider<chip::DeviceLayer::Internal::ESP32Config>;
#endif

static_assert(sizeof(CONFIG_APP_VENDOR_NAME) - 1 <= chip::DeviceLayer::ConfigurationManager::kMaxVendorNameLength,
              "CONFIG_APP_VENDOR_NAME is longer than the Matter limit (32)");
static_assert(sizeof(CONFIG_APP_PRODUCT_NAME) - 1 <= chip::DeviceLayer::ConfigurationManager::kMaxProductNameLength,
              "CONFIG_APP_PRODUCT_NAME is longer than the Matter limit (32)");

class AppInstanceInfoProvider : public InstanceInfoBase {
public:
#if CHIP_DEVICE_CONFIG_ENABLE_DEVICE_INSTANCE_INFO_PROVIDER
    AppInstanceInfoProvider() = default;
#else
    AppInstanceInfoProvider() : InstanceInfoBase(chip::DeviceLayer::ConfigurationManagerImpl::GetDefaultInstance()) {}
#endif

    CHIP_ERROR GetVendorName(char *buf, size_t bufSize) override { return copy(CONFIG_APP_VENDOR_NAME, buf, bufSize); }
    CHIP_ERROR GetProductName(char *buf, size_t bufSize) override { return copy(CONFIG_APP_PRODUCT_NAME, buf, bufSize); }

    CHIP_ERROR GetSerialNumber(char *buf, size_t bufSize) override
    {
        uint8_t mac[6];
        if (!buf || esp_efuse_mac_get_default(mac) != ESP_OK) {
            return CHIP_ERROR_INTERNAL;
        }
        int n = snprintf(buf, bufSize, "%02X%02X%02X%02X%02X%02X", mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);
        return (n > 0 && static_cast<size_t>(n) < bufSize) ? CHIP_NO_ERROR : CHIP_ERROR_BUFFER_TOO_SMALL;
    }

private:
    static CHIP_ERROR copy(const char *src, char *buf, size_t bufSize)
    {
        size_t len = strlen(src);
        if (!buf || len >= bufSize) {
            return CHIP_ERROR_BUFFER_TOO_SMALL;
        }
        memcpy(buf, src, len + 1);
        return CHIP_NO_ERROR;
    }
};

constexpr uint16_t kTempToleranceCenti = 20;    /* SHT40 typ. accuracy 0.2 degC (DS v7.3 table 2) */
constexpr uint16_t kRhToleranceCenti = 180;     /* SHT40 typ. accuracy 1.8 %RH (DS v7.3 table 1) */
constexpr uint32_t kBatCapacityMah = 1550;      /* CR123A nominal (Panasonic datasheet, July 2024) */
constexpr char kBatIec[] = "CR17345";           /* IEC designation of the CR123A (Energizer 123 datasheet) */
constexpr char kBatDescription[] = "1x CR123A, buck-boost 3.3 V";
constexpr char kBatReplacement[] = "Replace with a new CR123A (primary lithium, never recharge)";

void notify(mb_event_t ev)
{
    if (s_cfg.cb) {
        s_cfg.cb(ev, s_cfg.ctx);
    }
}

/* Runs on the Matter thread. */
void apply_tx_power()
{
#if CHIP_DEVICE_CONFIG_ENABLE_THREAD
    otInstance *ot = esp_openthread_get_instance();
    if (!ot) {
        return;
    }
    chip::DeviceLayer::ThreadStackMgr().LockThreadStack();
    otPlatRadioSetTransmitPower(ot, s_tx_power.load());
    int8_t now = 0;
    otPlatRadioGetTransmitPower(ot, &now);
    chip::DeviceLayer::ThreadStackMgr().UnlockThreadStack();
    ESP_LOGI(TAG, "802.15.4 TX power set to %d dBm", now);
#endif
}

void refresh_fabric_count()
{
    s_fabric_count = static_cast<uint8_t>(chip::Server::GetInstance().GetFabricTable().FabricCount());
}

void set_power_source_endpoint_list()
{
    chip::EndpointId eps[] = {MB_ENDPOINT_ROOT, MB_ENDPOINT_TEMPERATURE, MB_ENDPOINT_HUMIDITY};
    CHIP_ERROR err = PowerSourceServer::Instance().SetEndpointList(MB_ENDPOINT_ROOT, chip::Span<chip::EndpointId>(eps));
    if (err != CHIP_NO_ERROR) {
        ESP_LOGE(TAG, "PowerSource EndpointList: %" CHIP_ERROR_FORMAT, err.Format());
    }
}

void app_event_cb(const ChipDeviceEvent *event, intptr_t arg)
{
    (void)arg;
    namespace DeviceEventType = chip::DeviceLayer::DeviceEventType;
    switch (event->Type) {
    case DeviceEventType::kServerReady:
        refresh_fabric_count();
        set_power_source_endpoint_list();
        apply_tx_power();
        s_server_ready = true;
        ESP_LOGI(TAG, "server ready, %u fabric(s)", s_fabric_count.load());
        notify(MB_EVT_SERVER_READY);
        break;
    case DeviceEventType::kCommissioningComplete:
        refresh_fabric_count();
        ESP_LOGI(TAG, "commissioning complete");
        notify(MB_EVT_COMMISSIONED);
        break;
    case DeviceEventType::kCommissioningWindowOpened:
        s_window_open = true;
        notify(MB_EVT_WINDOW_OPENED);
        break;
    case DeviceEventType::kCommissioningWindowClosed:
        s_window_open = false;
        notify(MB_EVT_WINDOW_CLOSED);
        break;
    case DeviceEventType::kFailSafeTimerExpired:
        ESP_LOGW(TAG, "commissioning failed: fail-safe expired");
        break;
    case DeviceEventType::kFabricRemoved: {
        refresh_fabric_count();
        ESP_LOGI(TAG, "fabric removed, %u left", s_fabric_count.load());
        /* Same policy as the ESP-Matter examples: after the last fabric is
         * removed the Thread credentials are still present, so offer one
         * on-network (DNS-SD) window; BLE is not re-enabled automatically. */
        auto &mgr = chip::Server::GetInstance().GetCommissioningWindowManager();
        if (s_fabric_count == 0 && !mgr.IsCommissioningWindowOpen()) {
            CHIP_ERROR err = mgr.OpenBasicCommissioningWindow(
                chip::System::Clock::Seconds16(s_cfg.commissioning_window_s),
                chip::CommissioningWindowAdvertisement::kDnssdOnly);
            if (err != CHIP_NO_ERROR) {
                ESP_LOGE(TAG, "open window after fabric removal: %" CHIP_ERROR_FORMAT, err.Format());
            }
        }
        notify(MB_EVT_FABRIC_REMOVED);
        break;
    }
#if CHIP_DEVICE_CONFIG_ENABLE_THREAD
    case DeviceEventType::kThreadConnectivityChange:
        if (event->ThreadConnectivityChange.Result == chip::DeviceLayer::kConnectivity_Established) {
            s_thread_attached = true;
            notify(MB_EVT_THREAD_ATTACHED);
        } else if (event->ThreadConnectivityChange.Result == chip::DeviceLayer::kConnectivity_Lost) {
            s_thread_attached = false;
            notify(MB_EVT_THREAD_DETACHED);
        }
        break;
    case DeviceEventType::kThreadStateChange:
        /* The radio PIB is re-initialised to the maximum table power when the
         * 802.15.4 driver is (re)enabled; re-apply the configured value. */
        apply_tx_power();
        break;
#endif
    case DeviceEventType::kBLEDeinitialized:
        s_ble_released = true;
        ESP_LOGI(TAG, "BLE deinitialized (commissioning-only BLE)");
        break;
    default:
        break;
    }
}

esp_err_t identification_cb(identification::callback_type_t type, uint16_t endpoint_id, uint8_t effect_id,
                            uint8_t effect_variant, void *priv_data)
{
    (void)endpoint_id;
    (void)effect_id;
    (void)effect_variant;
    (void)priv_data;
    if (type == identification::callback_type_t::START || type == identification::callback_type_t::EFFECT) {
        notify(MB_EVT_IDENTIFY_START);
    } else if (type == identification::callback_type_t::STOP) {
        notify(MB_EVT_IDENTIFY_STOP);
    }
    return ESP_OK;
}

esp_err_t attribute_update_cb(attribute::callback_type_t type, uint16_t endpoint_id, uint32_t cluster_id,
                              uint32_t attribute_id, esp_matter_attr_val_t *val, void *priv_data)
{
    /* Sensor device: no writable application attributes. */
    return ESP_OK;
}

esp_err_t add_power_source(node_t *node)
{
    endpoint_t *root = endpoint::get(node, MB_ENDPOINT_ROOT);
    if (!root) {
        return ESP_ERR_INVALID_STATE;
    }
    endpoint::power_source::config_t ps;
    ps.power_source.status = chip::to_underlying(PowerSource::PowerSourceStatusEnum::kActive);
    ps.power_source.order = 0;
    strncpy(ps.power_source.description, kBatDescription, sizeof(ps.power_source.description) - 1);
    ps.power_source.feature_flags = cluster::power_source::feature::battery::get_id() |
                                    cluster::power_source::feature::replaceable::get_id();
    ps.power_source.features.battery.bat_charge_level = chip::to_underlying(PowerSource::BatChargeLevelEnum::kOk);
    ps.power_source.features.battery.bat_replacement_needed = false;
    ps.power_source.features.battery.bat_replaceability =
        chip::to_underlying(PowerSource::BatReplaceabilityEnum::kUserReplaceable);
    strncpy(ps.power_source.features.replaceable.bat_replacement_description, kBatReplacement,
            sizeof(ps.power_source.features.replaceable.bat_replacement_description) - 1);
    ps.power_source.features.replaceable.bat_quantity = 1;
    esp_err_t err = endpoint::power_source::add(root, &ps);
    if (err != ESP_OK) {
        return err;
    }
    cluster_t *c = cluster::get(root, PowerSource::Id);
    if (!c) {
        return ESP_ERR_INVALID_STATE;
    }
    namespace psa = cluster::power_source::attribute;
    psa::create_bat_voltage(c, nullable<uint32_t>(), nullable<uint32_t>(0), nullable<uint32_t>(6000));
    psa::create_bat_percent_remaining(c, nullable<uint8_t>(), nullable<uint8_t>(0), nullable<uint8_t>(200));
    psa::create_bat_present(c, true);
    psa::create_bat_iec_designation(c, const_cast<char *>(kBatIec), strlen(kBatIec));
    psa::create_bat_approved_chemistry(c, chip::to_underlying(PowerSource::BatApprovedChemistryEnum::kLithiumManganeseDioxide),
                                       0, 0xFF);
    psa::create_bat_capacity(c, kBatCapacityMah, 0, UINT32_MAX);
    return ESP_OK;
}

} // namespace

extern "C" esp_err_t mb_init(const mb_config_t *cfg)
{
    if (!cfg) {
        return ESP_ERR_INVALID_ARG;
    }
    s_cfg = *cfg;
    s_tx_power = cfg->thread_tx_power_dbm;

    /* Must be registered before esp_matter::start() (setup_providers()). */
    static AppInstanceInfoProvider s_instance_info;
    set_custom_device_instance_info_provider(&s_instance_info);

    node::config_t node_config;
    node_t *node = node::create(&node_config, attribute_update_cb, identification_cb);
    if (!node) {
        ESP_LOGE(TAG, "node create failed");
        return ESP_FAIL;
    }

    endpoint::temperature_sensor::config_t tcfg;
    tcfg.temperature_measurement.measured_value = nullable<int16_t>();
    tcfg.temperature_measurement.min_measured_value = nullable<int16_t>(-4000);
    tcfg.temperature_measurement.max_measured_value = nullable<int16_t>(12500);
    endpoint_t *t_ep = endpoint::temperature_sensor::create(node, &tcfg, ENDPOINT_FLAG_NONE, nullptr);
    endpoint::humidity_sensor::config_t hcfg;
    hcfg.relative_humidity_measurement.measured_value = nullable<uint16_t>();
    hcfg.relative_humidity_measurement.min_measured_value = nullable<uint16_t>(0);
    hcfg.relative_humidity_measurement.max_measured_value = nullable<uint16_t>(10000);
    endpoint_t *h_ep = endpoint::humidity_sensor::create(node, &hcfg, ENDPOINT_FLAG_NONE, nullptr);
    if (!t_ep || !h_ep) {
        ESP_LOGE(TAG, "sensor endpoint create failed");
        return ESP_FAIL;
    }
    if (endpoint::get_id(t_ep) != MB_ENDPOINT_TEMPERATURE || endpoint::get_id(h_ep) != MB_ENDPOINT_HUMIDITY) {
        ESP_LOGE(TAG, "unexpected endpoint ids %u/%u", endpoint::get_id(t_ep), endpoint::get_id(h_ep));
        return ESP_ERR_INVALID_STATE;
    }
    cluster::temperature_measurement::attribute::create_tolerance(
        cluster::get(t_ep, TemperatureMeasurement::Id), kTempToleranceCenti);
    cluster::relative_humidity_measurement::attribute::create_tolerance(
        cluster::get(h_ep, RelativeHumidityMeasurement::Id), kRhToleranceCenti);

    esp_err_t err = add_power_source(node);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "power source: %s", esp_err_to_name(err));
        return err;
    }

#if CHIP_DEVICE_CONFIG_ENABLE_THREAD
    static esp_openthread_platform_config_t ot_cfg = {};
    ot_cfg.radio_config.radio_mode = RADIO_MODE_NATIVE;
    ot_cfg.host_config.host_connection_mode = HOST_CONNECTION_MODE_NONE;
    ot_cfg.port_config.storage_partition_name = "nvs";
    ot_cfg.port_config.netif_queue_size = 10;
    ot_cfg.port_config.task_queue_size = 10;
    set_openthread_platform_config(&ot_cfg);
#endif
    return ESP_OK;
}

extern "C" esp_err_t mb_start(void)
{
    esp_err_t err = esp_matter::start(app_event_cb);
    s_started = (err == ESP_OK);
    return err;
}

/* esp_matter 1.6 serves Temperature Measurement and Relative Humidity
 * Measurement from code-driven ServerCluster objects (data_model_provider/
 * clusters/.../integration.cpp) that keep their own MeasuredValue. Reads go to
 * those objects first, so attribute::update(), which only writes esp_matter's
 * attribute store, never reaches a controller: it kept reading the initial
 * null, shown as 0 by Apple Home. The value has to be set on the cluster object
 * itself, on the Matter thread. nullptr until the server has registered it. */
template <typename T>
static T *find_server_cluster(chip::EndpointId endpoint, chip::ClusterId cluster)
{
    chip::app::ServerClusterInterface *c =
        esp_matter::data_model::provider::get_instance().registry().Get(chip::app::ConcreteClusterPath(endpoint, cluster));
    return static_cast<T *>(c);   /* the registry holds exactly this type for this path */
}

extern "C" void mb_publish_temperature(bool is_null, int16_t centi_c)
{
    chip::DeviceLayer::SystemLayer().ScheduleLambda([is_null, centi_c]() {
        auto *c = find_server_cluster<chip::app::Clusters::TemperatureMeasurementCluster>(MB_ENDPOINT_TEMPERATURE,
                                                                                         TemperatureMeasurement::Id);
        if (!c) {
            ESP_LOGW(TAG, "temperature cluster not registered yet, value dropped");
            return;
        }
        chip::app::DataModel::Nullable<int16_t> v;
        if (!is_null) {
            v.SetNonNull(centi_c);
        }
        CHIP_ERROR err = c->SetMeasuredValue(v);
        if (err != CHIP_NO_ERROR) {
            ESP_LOGE(TAG, "temperature MeasuredValue %d: %" CHIP_ERROR_FORMAT, centi_c, err.Format());
        }
    });
}

extern "C" void mb_publish_humidity(bool is_null, uint16_t centi_pct)
{
    chip::DeviceLayer::SystemLayer().ScheduleLambda([is_null, centi_pct]() {
        auto *c = find_server_cluster<chip::app::Clusters::RelativeHumidityMeasurementCluster>(
            MB_ENDPOINT_HUMIDITY, RelativeHumidityMeasurement::Id);
        if (!c) {
            ESP_LOGW(TAG, "humidity cluster not registered yet, value dropped");
            return;
        }
        chip::app::DataModel::Nullable<uint16_t> v;
        if (!is_null) {
            v.SetNonNull(centi_pct);
        }
        CHIP_ERROR err = c->SetMeasuredValue(v);
        if (err != CHIP_NO_ERROR) {
            ESP_LOGE(TAG, "humidity MeasuredValue %u: %" CHIP_ERROR_FORMAT, centi_pct, err.Format());
        }
    });
}

extern "C" void mb_publish_battery(const mb_battery_t *battery)
{
    if (!battery) {
        return;
    }
    const mb_battery_t b = *battery;
    chip::DeviceLayer::SystemLayer().ScheduleLambda([b]() {
        esp_matter_attr_val_t v = b.voltage_valid ? esp_matter_nullable_uint32(nullable<uint32_t>(b.voltage_mv))
                                                  : esp_matter_nullable_uint32(nullable<uint32_t>());
        attribute::update(MB_ENDPOINT_ROOT, PowerSource::Id, PowerSource::Attributes::BatVoltage::Id, &v);
        v = b.percent_valid ? esp_matter_nullable_uint8(nullable<uint8_t>(b.percent_half))
                            : esp_matter_nullable_uint8(nullable<uint8_t>());
        attribute::update(MB_ENDPOINT_ROOT, PowerSource::Id, PowerSource::Attributes::BatPercentRemaining::Id, &v);
        v = esp_matter_enum8(b.charge_level);
        attribute::update(MB_ENDPOINT_ROOT, PowerSource::Id, PowerSource::Attributes::BatChargeLevel::Id, &v);
        v = esp_matter_bool(b.replacement_needed);
        attribute::update(MB_ENDPOINT_ROOT, PowerSource::Id, PowerSource::Attributes::BatReplacementNeeded::Id, &v);
        v = esp_matter_bool(b.present);
        attribute::update(MB_ENDPOINT_ROOT, PowerSource::Id, PowerSource::Attributes::BatPresent::Id, &v);
    });
}

extern "C" void mb_open_commissioning_window(void)
{
    CHIP_ERROR sched = chip::DeviceLayer::PlatformMgr().ScheduleWork([](intptr_t) {
        auto &server = chip::Server::GetInstance();
        auto &mgr = server.GetCommissioningWindowManager();
        if (mgr.IsCommissioningWindowOpen()) {
            /* 0.6.6: a triple press while the window is open restarts its full
             * duration (it used to do nothing, and a window opened at boot could
             * close in the middle of a pairing started late). Not while a
             * commissioner holds the fail-safe: that pairing is in progress. */
            if (server.GetFailSafeContext().IsFailSafeArmed()) {
                ESP_LOGI(TAG, "commissioning in progress: window left as it is");
                notify(MB_EVT_WINDOW_OPENED);
                return;
            }
            ESP_LOGI(TAG, "commissioning window open: restarting it for %u s", s_cfg.commissioning_window_s);
            mgr.CloseCommissioningWindow();
        }
        const bool has_fabric = server.GetFabricTable().FabricCount() > 0;
        if (!has_fabric && s_ble_released) {
            /* The BLE stack cannot be started again in this boot (BLEManagerImpl
             * ignores advertising requests once its memory is released), so a
             * "BLE + on-network" window would be invisible to a phone. */
            ESP_LOGW(TAG, "no fabric and BLE already released: a restart is needed to commission over BLE");
            notify(MB_EVT_WINDOW_NEEDS_RESTART);
            return;
        }
        const auto adv = has_fabric ? chip::CommissioningWindowAdvertisement::kDnssdOnly
                                    : chip::CommissioningWindowAdvertisement::kAllSupported;
        CHIP_ERROR err = mgr.OpenBasicCommissioningWindow(
            chip::System::Clock::Seconds16(s_cfg.commissioning_window_s), adv);
        if (err != CHIP_NO_ERROR) {
            ESP_LOGE(TAG, "open commissioning window: %" CHIP_ERROR_FORMAT, err.Format());
            notify(MB_EVT_WINDOW_FAILED);
        } else {
            ESP_LOGI(TAG, "commissioning window open for %u s (%s)", s_cfg.commissioning_window_s,
                     has_fabric ? "on-network, existing fabrics kept" : "BLE + on-network");
        }
    });
    if (sched != CHIP_NO_ERROR) {
        ESP_LOGE(TAG, "schedule commissioning window: %" CHIP_ERROR_FORMAT, sched.Format());
        notify(MB_EVT_WINDOW_FAILED);
    }
}

extern "C" void mb_set_tx_power(int8_t dbm)
{
    s_tx_power = dbm;
    CHIP_ERROR err = chip::DeviceLayer::PlatformMgr().ScheduleWork([](intptr_t) { apply_tx_power(); });
    if (err != CHIP_NO_ERROR) {
        ESP_LOGE(TAG, "schedule TX power update: %" CHIP_ERROR_FORMAT, err.Format());
    }
}

extern "C" void mb_erase_and_restart(void)
{
    ESP_LOGW(TAG, "erasing the nvs partition (fabrics, Thread dataset, settings) and restarting");
    nvs_flash_deinit();                         /* an error only means it was not initialised */
    esp_err_t err = nvs_flash_erase();
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "nvs erase: %s", esp_err_to_name(err));
    }
    esp_restart();
}

extern "C" void mb_factory_reset(void)
{
    if (!s_started) {
        /* esp_matter::factory_reset() only queues work for the Matter event
         * loop; without the loop nothing would be erased and nothing restarted. */
        ESP_LOGW(TAG, "factory reset: Matter is not running");
        mb_erase_and_restart();
        return;
    }
    ESP_LOGW(TAG, "factory reset: clearing fabrics, Thread dataset and Matter KVS");
    esp_matter::factory_reset();
}

extern "C" void mb_get_status(mb_status_t *out)
{
    if (!out) {
        return;
    }
    out->fabric_count = s_fabric_count;
    out->window_open = s_window_open;
    out->thread_attached = s_thread_attached;
    out->server_ready = s_server_ready;
}

#if CHIP_DEVICE_CONFIG_ENABLE_THREAD && CONFIG_APP_EARLY_TX_POWER
/* ---- 802.15.4 TX power from the very first frame (firmware 0.6.5) ----------
 *
 * esp_ieee802154_enable() -> ieee802154_mac_init() -> ieee802154_pib_init()
 * sets every channel of the power table to the maximum of the chip's table
 * (+20 dBm on ESP32-H2; ESP-IDF v5.5.5 components/ieee802154/driver/
 * esp_ieee802154_pib.c), and the ESP OpenThread radio port ignores the
 * per-frame TX power. apply_tx_power() only runs at kServerReady. A
 * commissioned device attaches as soon as OpenThread starts, so its first
 * MLE frames went out at +20 dBm: on the first H2W-123 board, booted from the
 * CR123A, the rail dropped and the TPS3839 reset the chip about 50 ms after
 * "OT_STATE: netif up", in a loop (UART log 2026-12-02). A device booted on a
 * 3.3 V supply survived those frames and then ran on the cell at 5 dBm.
 *
 * The link option -Wl,--wrap=esp_ieee802154_enable (CMakeLists.txt) routes the
 * call from the OpenThread radio port here, so the configured power is in the
 * PIB before OpenThread can transmit. */
#include <esp_ieee802154.h>

extern "C" esp_err_t __real_esp_ieee802154_enable(void);

extern "C" esp_err_t __wrap_esp_ieee802154_enable(void)
{
    esp_err_t err = __real_esp_ieee802154_enable();
    if (err == ESP_OK) {
        esp_err_t perr = esp_ieee802154_set_txpower(s_tx_power.load());
        ESP_LOGI(TAG, "802.15.4 enabled, TX power %d dBm before the first frame (%s)", s_tx_power.load(),
                 esp_err_to_name(perr));
    }
    return err;
}
#endif
