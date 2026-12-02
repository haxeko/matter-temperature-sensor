idf_component_register(SRCS "maint_console.c"
                       INCLUDE_DIRS "include"
                       PRIV_REQUIRES console esp_system esp_hw_support esp_timer freertos log board)
