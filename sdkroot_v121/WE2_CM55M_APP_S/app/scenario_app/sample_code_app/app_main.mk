override SCENARIO_APP_SUPPORT_LIST := $(APP_TYPE)

####################
## Sensor Option  ##
## - HM01B0_MONO  ##
## - HM11B1_MONO  ##
## - HM0360_BAYER ##
## - HM0360_MONO  ##
## - HM0360_MIPI  ##
## - HM2170_BAYER ##
## - HM2170_MIPI  ##
####################
ifeq ($(EVK), HX6538_NB_EVB_WLCSP65)
#CIS ?= HM0360_MONO
CIS ?= HM0360_MIPI
else ifeq ($(EVK), HX6538_ISM028_03M)
#CIS ?= HM0360_MONO
CIS ?= HM0360_MIPI
#CIS ?= HM0360_BAYER
else ifeq ($(EVK), HX6538_AIoT_EVB_QFN88_V10) 
#CIS ?= HM0360_MONO
CIS ?= HM0360_BAYER
endif
##############################
## Transmit Protocol Option ##
## - UART					##
## - SPI_MASTER				##
## - SPI_SLAVE				##
##############################
#TRANSMIT_PROTOCOL ?= SPI_MASTER
TRANSMIT_PROTOCOL ?= SPI_SLAVE

##################################
## Algorithm Config Option      ##
## - YOLO_FASTEST               ##
## - TFLITE_MICRO_GOOGLE_PERSON ##
## - HMX_ALGO                   ##
## - CUSTOM_ALGO                ##
##################################
TFLITE_ALGO ?= CUSTOM_ALGO
#TFLITE_ALGO ?= CUSTOM_YOLO_ALGO
#TFLITE_ALGO ?= YOLO_FASTEST
FLASH_AS_SRAM_ENABLE ?= 1

ifneq ("$(TFLITE_ALGO)","")
    APPL_DEFINES += -DTFLITE_ALGO_ENABLED
endif

ifeq ($(FLASH_AS_SRAM_ENABLE), 1)
    APPL_DEFINES += -DFLASH_AS_SRAM
endif
####################################
##    Software ISP APPL_DEFINES   ##
####################################
#SW_ISP ?= 0
SW_ISP ?= 1

##############
## FreeRTOS ##
##############
FREERTOS_SUPPORT ?= 0

################
## Config APP ##
################
include $(SCENARIO_APP_ROOT)/app_api/app_api.inc
APPL_APP_ROOT = $(SCENARIO_APP_ROOT)/$(APP_TYPE)

####################
## C source files ##
####################
ifeq ($(FREERTOS_SUPPORT), 0)
ifeq ($(SW_ISP), 1)
APPL_APP_CSRC_LIST = src/app_main.c
else
APPL_APP_CSRC_LIST = src/app_main.c
endif
else ifeq ($(FREERTOS_SUPPORT), 1)
APPL_APP_CSRC_LIST = src/app_main_freertos.c
endif
                     
APPL_APP_CSRC_LIST += src/app_i2c_cmd.c
                     
ifeq ($(TRANSMIT_PROTOCOL), UART)
APPL_APP_CSRC_LIST += src/app_uart_cmd.c
endif

#####################
## CC source files ##
#####################
ifeq ($(TFLITE_ALGO), TFLITE_MICRO_GOOGLE_PERSON)
APPL_APP_CCSRC_LIST = src/google_person/app_algo.cc \
                      src/google_person/person_detect_model_data_vela.cc
else ifeq ($(TFLITE_ALGO), YOLO_FASTEST)
APPL_APP_CCSRC_LIST = src/yolo_fastest/app_algo.cc \
					  src/yolo_fastest/yolo_coco_vela.cc
else ifeq ($(TFLITE_ALGO), HMX_ALGO)
include $(APPL_APP_ROOT)/hmx_algo.inc
else ifeq ($(TFLITE_ALGO), CUSTOM_ALGO)
APPL_APP_CCSRC_LIST = src/custom_algo/app_algo_custom.cc \
                      src/custom_algo/quantized_model_16_int8_vela.cc \
					  src/custom_algo/test_image.cc
#                      src/custom_algo/yolo_coco_vela.cc
else ifeq ($(TFLITE_ALGO), CUSTOM_YOLO_ALGO)
APPL_APP_CCSRC_LIST = src/custom_yolo/app_algo.cc \
					  src/custom_yolo/model_vela.tflite.cc
#					  src/custom_yolo/custom_yolo.cc
endif

##################
## Header files ##
##################
APPL_APP_INCDIR_LIST = include
ifeq ($(TFLITE_ALGO), HMX_ALGO)
APPL_APP_INCDIR_LIST += include/hmx_algo
endif

## append file path
APPL_APP_CSRCS = $(addprefix $(APPL_APP_ROOT)/, $(APPL_APP_CSRC_LIST))
APPL_APP_CCSRCS = $(addprefix $(APPL_APP_ROOT)/, $(APPL_APP_CCSRC_LIST))
APPL_APP_INCDIRS = $(addprefix $(APPL_APP_ROOT)/, $(APPL_APP_INCDIR_LIST))


##
# library support feature
# Add new library here
# The source code should be loacted in ~\library\{lib_name}\
##
LIB_SEL = sensordp pwrmgmt spi_ptl i2c_comm
LIB_SEL += img_proc 
#LIB_SEL += audio
LIB_SEL += spi_psram

ifneq ("$(TFLITE_ALGO)","")
LIB_SEL += img_proc 
LIB_SEL += tflmtag2209_u55tag2205
ifeq ($(TFLITE_ALGO), HMX_ALGO)
LIB_SEL += hx_vip_algo
endif
endif

LIB_SEL += spi_eeprom

ifeq ($(FREERTOS_SUPPORT), 1)
override OS_SEL := freertos_10_5_1
override OS_HAL := n
override MPU := n
APPL_DEFINES += -DOS_FREERTOS
else
override undefine OS_SEL
endif
override TRUSTZONE := y
override TRUSTZONE_TYPE := security
override TRUSTZONE_FW_TYPE := 1

ifeq ($(CORE_SETTING), DUAL_CORE)
override EPII_USECASE_SEL := drv_dualcore_cm55m_s_only
APPL_DEFINES += -DWE2_DUAL_CORE
else ifeq ($(CORE_SETTING), SINGLE_CORE)
APPL_DEFINES += -DWE2_SINGLE_CORE
override EPII_USECASE_SEL := drv_singlecore_cm55m_s_only
endif

override CIS_SEL := HM_COMMON

ifeq ($(strip $(TOOLCHAIN)), arm)
override LINKER_SCRIPT_FILE := $(SCENARIO_APP_ROOT)/$(APP_TYPE)/TrustZone_S_ONLY.sct
else#TOOLChain
override LINKER_SCRIPT_FILE := $(SCENARIO_APP_ROOT)/$(APP_TYPE)/TrustZone_S_ONLY.ld
endif

####################################
## Transmit Protocol APPL_DEFINES ##
####################################
APPL_DEFINES += -DI2C_COMM
ifeq ($(TRANSMIT_PROTOCOL), UART)
	APPL_DEFINES += -DUART_PROTOCOL
else ifeq ($(TRANSMIT_PROTOCOL), SPI_MASTER)
	APPL_DEFINES += -DSPI_MASTER_SEND
else ifeq ($(TRANSMIT_PROTOCOL), SPI_SLAVE)
	APPL_DEFINES += -DSPI_SLAVE_SEND
endif
APPL_DEFINES += -DDUCERETECH=121
APPL_DEFINES += -DLOW_FPS
APPL_DEFINES += -DDUAL_RESOLUTION
APPL_DEFINES += -DDUAL_CIS
APPL_DEFINES += -DMODEL_SW
APPL_DEFINES += -DCIS_MODE=1
APPL_DEFINES += -DBRIGHTER
APPL_DEFINES += -DPMU_WAKE_PA0
APPL_DEFINES += -DSAVE_IMG_IN_FLASH

ifeq ($(TFLITE_ALGO), CUSTOM_ALGO)
APPL_DEFINES += -DCUSTOM_MODEL 
#-DCUSTOM_MODEL_TESTIMG
endif
ifeq ($(TFLITE_ALGO), CUSTOM_YOLO_ALGO)
APPL_DEFINES += -DCUSTOM_YOLO
endif
####################################
##    Software ISP APPL_DEFINES   ##
####################################
ifeq ($(SW_ISP), 1)
## TFBBPI / HW55_BGR
SWISP_V3_OUTPUT ?= HW55_BGR 

APPL_DEFINES += -DBAYER_SWISP

ifeq ($(SWISP_V3_OUTPUT), HW55_BGR)
		APPL_DEFINES += -DHW55_BGR
else ifeq ($(SWISP_V3_OUTPUT), TFBBPI)
		APPL_DEFINES += -DTFBBPI
endif
endif