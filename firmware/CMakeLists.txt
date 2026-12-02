# ESP-IDF project: Matter-over-Thread temperature/humidity sensor (ESP32-H2-WROOM-02C, 1x CR123A).
# ESP-Matter is consumed as a managed component (see main/idf_component.yml), so no
# ESP_MATTER_PATH checkout is needed to build.
cmake_minimum_required(VERSION 3.16)

# Firmware version: the only place to change it (see CHANGELOG.md). Bump it for
# every build that leaves the developer's machine. PROJECT_VER is the Matter
# Basic Information SoftwareVersionString (Apple Home: "Firmware") and the
# esp_app_desc version printed by `status`; PROJECT_VER_NUMBER is the Matter
# SoftwareVersion and must always increase: major * 10000 + minor * 100 + patch.
set(PROJECT_VER "0.6.3")
set(PROJECT_VER_NUMBER 603)

include($ENV{IDF_PATH}/tools/cmake/project.cmake)

project(th_sensor)

# Same compile options as the ESP-Matter examples of the locked release.
idf_build_set_property(CXX_COMPILE_OPTIONS "-std=gnu++17;-Os;-DCHIP_HAVE_CONFIG_H;-Wno-overloaded-virtual" APPEND)
idf_build_set_property(C_COMPILE_OPTIONS "-Os" APPEND)
idf_build_set_property(COMPILE_OPTIONS "-Wno-format-nonliteral;-Wno-format-security" APPEND)
