idf_component_register(SRCS "matter_bridge.cpp"
                       INCLUDE_DIRS "include"
                       PRIV_REQUIRES espressif__esp_matter openthread ieee802154 esp_system nvs_flash log)

target_compile_options(${COMPONENT_LIB} PRIVATE "-DCHIP_HAVE_CONFIG_H")
# Configured 802.15.4 TX power from the first frame: see __wrap_esp_ieee802154_enable
# in matter_bridge.cpp (the driver starts at the chip's maximum, +20 dBm).
if(CONFIG_APP_EARLY_TX_POWER)
    target_link_libraries(${COMPONENT_LIB} INTERFACE "-Wl,--wrap=esp_ieee802154_enable")
endif()
