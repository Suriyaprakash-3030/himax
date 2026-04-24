#include "app_platform.h"
#include "app_api.h"
#include "app_sys_info_cmd.h"
#include "app_datapath.h"
#include "app_board.h"
#include "app_xdma_cfg.h"
#if defined(WE2_SINGLE_CORE)
#include "app_i2c_cmd.h"
#endif
#if defined(UART_PROTOCOL) && defined(WE2_SINGLE_CORE)
#include "app_uart_cmd.h"
#endif
#include "app_pmu.h"
#ifdef TFLITE_ALGO_ENABLED
#include "app_algo.h"
#endif
#ifdef FLASH_AS_SRAM
#include "app_flash.h"
#include "spi_eeprom_comm.h"
#endif

#include "hx_drv_pmu.h"
#include "hx_drv_scu.h"
#include "hx_drv_scu_export.h"
#ifdef DUAL_CIS
uint8_t gpio_val;
#endif    
#ifdef BAYER_SWISP
#include "BAYER_SWISP.h"
#endif//#ifdef BAYER_SWISP

#define PD
#define TIME_DEBUG


/* local variables */
static uint16_t data_types =  TX_DATA_META | TX_DATA_JPEG ;//;//TX_DATA_JPEG   
#if defined(UART_PROTOCOL) && defined(WE2_SINGLE_CORE)
static uint32_t uart_id = UART_1_ID;
#endif
static volatile uint8_t g_wdma1_data[0/*WDMA1_SIZE*/] __ALIGNED(__SCB_DCACHE_LINE_SIZE) = {};
static volatile uint8_t g_wdma2_data[WDMA2_SLOT_SIZE*WDMA2_CYCLIC_BUF_CNT] __ALIGNED(__SCB_DCACHE_LINE_SIZE) = {};
static volatile uint8_t g_wdma3_data[WDMA3_SIZE] __ALIGNED(__SCB_DCACHE_LINE_SIZE) = {};
static volatile uint8_t g_jpeg_autofill_data[JPEG_AUTOFILL_SIZE] __ALIGNED(__SCB_DCACHE_LINE_SIZE) = {};
#ifdef TFLITE_ALGO_ENABLED
static ALGO_RESULT algo_result;
#endif
#if defined(WE2_SINGLE_CORE)
static void priv_i2c_cstm_cmd_handler(uint8_t cmd_id, uint8_t *cmd_payload, uint16_t cmd_payload_len);
#endif

#ifdef BAYER_SWISP
    #ifdef TFBBPI
    unsigned char helium_yuv420_data[DP_HW5X5_OUT_WIDTH*DP_HW5X5_OUT_HEIGHT*3/2] __attribute__((section(".helium_yuv420_data")));
    #endif
#endif



#ifdef PD
#ifdef PMU_WAKE_PA0
#define PA0_WAKEUP HX_AON_GPIO_0
#endif
//#define SYS_RTC_MS     (500)//(5*1000)//(10*1000)//initial = 180ms ,Run = 136ms
    #define SYS_RTC_MS     (200)//(5*1000)//(10*1000)//initial = 180ms ,Run = 136ms
#define SLP1_QUICKBOOT	(1) //pmu sleep 1 quick boot 0 or 1

#ifdef MODEL_SW
#define MODEL_EXECUTE 0
#define MODEL_STOP 0
static uint8_t model_execute = MODEL_EXECUTE;
#endif 
#ifdef LOW_FPS
static uint8_t frame_rate = 1;
uint8_t loop_cnt = 1;
#endif
#ifdef SAVE_IMG_IN_FLASH
enum{
    REC_IDLE=0,
    REC_SAVE,
    REC_RECALL
}
static save_mode = 0;
uint8_t *pBuffer = NULL;
#endif
void clear_wakeup_evt()
{
	uint32_t wakeup_event, wakeup_event1;
	hx_lib_pm_clear_event();
	hx_drv_pmu_get_ctrl(PMU_pmu_wakeup_EVT, &wakeup_event);
    dbg_printf(DBG_LESS_INFO, "after clear WakeupEvt=0x%x\n", wakeup_event);
	hx_drv_pmu_get_ctrl(PMU_pmu_wakeup_EVT1, &wakeup_event1);
    dbg_printf(DBG_LESS_INFO, "after clear WakeupEvt1=0x%x\n", wakeup_event1);
}

void clear_all_sysip_int()
{
#ifdef IP_rtc
	hx_drv_rtc_clear_alarm_int_status(RTC_ID_0);
	hx_drv_rtc_clear_alarm_int_status(RTC_ID_1);
	hx_drv_rtc_clear_alarm_int_status(RTC_ID_2);
#endif
#ifdef IP_timer
	hx_drv_timer_ClearIRQ(TIMER_ID_0);
	hx_drv_timer_ClearIRQ(TIMER_ID_1);
	hx_drv_timer_ClearIRQ(TIMER_ID_2);
	hx_drv_timer_ClearIRQ(TIMER_ID_3);
#ifdef WE2_SINGLE_CORE
	hx_drv_timer_ClearIRQ(TIMER_ID_4);
	hx_drv_timer_ClearIRQ(TIMER_ID_5);
	hx_drv_timer_ClearIRQ(TIMER_ID_6);
	hx_drv_timer_ClearIRQ(TIMER_ID_7);
	hx_drv_timer_ClearIRQ(TIMER_ID_8);
#endif
#endif
#ifdef IP_watchdog
	hx_drv_watchdog_irq_clear(WATCHDOG_ID_0);
	hx_drv_watchdog_irq_clear(WATCHDOG_ID_1);
#endif
#ifdef IP_gpio
	hx_drv_gpio_clr_int_status(AON_GPIO0);
	hx_drv_gpio_clr_int_status(AON_GPIO1);
	hx_drv_gpio_clr_int_status(SB_GPIO0);
	hx_drv_gpio_clr_int_status(SB_GPIO1);
#endif
#ifdef IP_hxautoi2c_mst
	hx_drv_hxautoi2c_clr_noack_int(HXAUTOI2CHC_INTSTATUS_DATA_NO_ACK);
	hx_drv_hxautoi2c_clr_noack_int(HXAUTOI2CHC_INTSTATUS_ADDR_NO_ACK);
#endif
}
#endif

#ifdef DUAL_RESOLUTION
static uint8_t resolution = OUTPUT_VGA;
uint8_t switch_counter = 0;
app_dp_cfg_t app_dp_cfg;
app_dp_cap_t app_dp_cap_set;
app_dp_jpg_enc_t dp_jpg_enc_settings;
void app_init(app_dp_cfg_t* app_dp_init_cfg)
#else
void app_init()
#endif
{
#ifndef DUAL_RESOLUTION
    app_dp_cfg_t app_dp_init_cfg = {0};
#endif
    APP_SPI_CFG_T spi_cfg;

#ifdef TFLITE_ALGO_ENABLED
#ifdef FLASH_AS_SRAM
    flash_init();
#endif
    //dbg_printf(DBG_LESS_INFO, "app_algo_init...\n");
    app_algo_init();
#endif

    /* PINMUX. */
    app_board_pinmux_settings();
	/*for pmu sleep1/sleep2*/
#ifdef PA0_WAKEUP
		hx_drv_scu_set_PA0_pinmux(SCU_PA0_PINMUX_AON_GPIO0_0, 1);
		hx_drv_gpio_set_input(AON_GPIO0);
#endif
#ifdef PA1_WAKEUP
		hx_drv_scu_set_PA1_pinmux(SCU_PA1_PINMUX_AON_GPIO1, 1);
		hx_drv_gpio_set_input(AON_GPIO1);
#endif

    /* SPI. */
    #ifdef SPI_MASTER_SEND /*master*/
    spi_cfg.mst_id = SPI_MST_1; /**< id*/
    spi_cfg.mst_freq = 25000000;  /**< frequency*/
    #endif

    #ifdef SPI_SLAVE_SEND /*slave*/
#ifdef DUCERETECH
#ifndef HX6538_ISM028_03M
    spi_cfg.slv_handshake_pin = HX_GPIO_11;             /**< handshake gpio pin number*/
    spi_cfg.slv_handshake_actv_lvl = HX_GPIO_HIGH;      /**< handshake gpio pin active level*/
#else    //HX_AON_GPIO_1 = FT_GPIO3 (ISM028)
    spi_cfg.slv_handshake_pin = HX_AON_GPIO_1;         /**< handshake gpio pin number*/
    spi_cfg.slv_handshake_actv_lvl = HX_GPIO_HIGH;     /**< handshake gpio pin active level*/
    // spi_cfg.slv_handshake_pin = HX_GPIO_11;             /**< handshake gpio pin number*/
    // spi_cfg.slv_handshake_actv_lvl = HX_GPIO_HIGH;      /**< handshake gpio pin active level*/
#endif    
#else    
	#ifdef HX6538_AIoT_EVB_QFN88_V10
    spi_cfg.slv_handshake_pin = HX_GPIO_2;         /**< handshake gpio pin number*/
    spi_cfg.slv_handshake_actv_lvl = HX_GPIO_HIGH;     /**< handshake gpio pin active level*/
	#else
    //HX_AON_GPIO_1 = FT_GPIO3 (ISM028)
    spi_cfg.slv_handshake_pin = HX_AON_GPIO_1;//HX_GPIO_2;         /**< handshake gpio pin number*/
    spi_cfg.slv_handshake_actv_lvl = HX_GPIO_HIGH;     /**< handshake gpio pin active level*/
#endif
    dbg_printf(DBG_LESS_INFO, "spi_cfg.slv_handshake_pin %02x\n", spi_cfg.slv_handshake_pin);
    dbg_printf(DBG_LESS_INFO, "spi_cfg.slv_handshake_actv_lvl %u\n", spi_cfg.slv_handshake_actv_lvl);
    #endif
#endif

	#if defined(SPI_MASTER_SEND) || defined(SPI_SLAVE_SEND)
    app_spi_init(&spi_cfg);
    #endif

    /* UART. */
	#if defined(UART_PROTOCOL) && defined(WE2_SINGLE_CORE)
	if(API_SUCC != app_uart_open(uart_id, 921600))
	{
		dbg_printf(DBG_LESS_INFO, "app_uart_open fail\n");
	}
    #endif

    /* I2C Slave. */
	#if defined(WE2_SINGLE_CORE)
    app_i2c_cmd_init(USE_DW_IIC_SLV_0);
    app_i2c_cmd_reg_cstm_feature(I2C_CMD_CSTM_FEATURE_1, (I2C_CMD_CSTM_CB)priv_i2c_cstm_cmd_handler);
	#endif
#ifdef DUAL_CIS
    app_gpio_set_mode(HX_GPIO_2, HX_GPIO_INPUT, 0);
    app_gpio_get_value(HX_GPIO_2, &gpio_val);
    // gpio_val = 0;   // Debug fix in 0
    dbg_printf(DBG_LESS_INFO, "GPIO PB8 = %x.\n", gpio_val);
        
#endif	
    //
#ifdef DUAL_RESOLUTION
    app_dp_get_def_init_cfg(app_dp_init_cfg);

    /* Sensor */
    app_sensor_init(app_dp_init_cfg);

    /* Datapath. */
    app_dp_init_cfg->wdma1 = (uint32_t)g_wdma1_data;
    app_dp_init_cfg->wdma2 = (uint32_t)g_wdma2_data;
    app_dp_init_cfg->wdma3 = (uint32_t)g_wdma3_data;
    app_dp_init_cfg->jpeg_auto_fill_data = (uint32_t)g_jpeg_autofill_data;
    app_dp_init_cfg->wdma2_cyclic_buffer_cnt = (uint8_t)WDMA2_CYCLIC_BUF_CNT;
    app_dp_init(app_dp_init_cfg);
#else
    app_dp_get_def_init_cfg(&app_dp_init_cfg);

    /* Sensor */
    app_sensor_init(&app_dp_init_cfg);

    /* Datapath. */
    app_dp_init_cfg.wdma1 = (uint32_t)g_wdma1_data;
    app_dp_init_cfg.wdma2 = (uint32_t)g_wdma2_data;
    app_dp_init_cfg.wdma3 = (uint32_t)g_wdma3_data;
    app_dp_init_cfg.jpeg_auto_fill_data = (uint32_t)g_jpeg_autofill_data;
    app_dp_init_cfg.wdma2_cyclic_buffer_cnt = (uint8_t)WDMA2_CYCLIC_BUF_CNT;
    app_dp_init(&app_dp_init_cfg);
#endif // DUAL_RESOLUTION
#ifdef DUCERETECH
    dbg_printf(DBG_LESS_INFO, "<Version: %d>", DUCERETECH);
#endif
}

void HM0360_stream(uint8_t enable)
{
	static HX_CIS_SensorSetting_t HM0360_stream_off[] = {
			{HX_CIS_I2C_Action_W, 0x0100, 0x00},
	};
	static HX_CIS_SensorSetting_t HM0360_stream_on[] = {
			{HX_CIS_I2C_Action_W, 0x0100, 0x02},
	};

	if(enable)
	{
	hx_drv_sensorctrl_set_xSleepCtrl(SENSORCTRL_XSLEEP_BY_CPU);
	hx_drv_sensorctrl_set_xSleep(1);
	board_delay_ms(2);
		if(hx_drv_cis_setRegTable(HM0360_stream_on, HX_CIS_SIZE_N(HM0360_stream_on, HX_CIS_SensorSetting_t))!= HX_CIS_NO_ERROR)
		{
		dbg_printf(DBG_LESS_INFO, "HM0360 off by app fail \r\n");
		return -1;
		}
	}
	else
	{
		if(hx_drv_cis_setRegTable(HM0360_stream_off, HX_CIS_SIZE_N(HM0360_stream_off, HX_CIS_SensorSetting_t))!= HX_CIS_NO_ERROR)
		{
		dbg_printf(DBG_LESS_INFO, "HM0360 off by app fail \r\n");
		return -1;
		}
	board_delay_ms(2);
	hx_drv_sensorctrl_set_xSleepCtrl(SENSORCTRL_XSLEEP_BY_CPU);
	hx_drv_sensorctrl_set_xSleep(0);
	}
}

uint32_t dec_raw_addr = 0, dec_width = 0, dec_height = 0, enc_jpg_addr = 0, enc_jpg_size = 0;

void app_main()
{
#ifndef DUAL_RESOLUTION 
	app_dp_cap_t app_dp_cap_set;
#endif
	uint32_t wakeup_event;
	uint32_t wakeup_event1;
    app_dp_jpg_enc_t dp_jpg_enc_settings;
//	uint32_t dec_raw_addr = 0, dec_width = 0, dec_height = 0, enc_jpg_addr = 0, enc_jpg_size = 0;
	AppCfgCustGpio_t gpio_cfg = {0};
	loop_cnt = 1;
	uint32_t ts_s0 = 0, ts_s1 = 0;
	
	
    #ifdef BAYER_SWISP 
	    #ifdef HW55_BGR
            uint32_t wdma3_ch1_startaddr;
    		uint32_t wdma3_total_size;
		#endif//#ifdef HW55_BGR
	#endif//#ifdef BAYER_SWISP 
// dbg_printf(DBG_LESS_INFO, "ABC_sample_code_app.\n");
// xprintf("AWB_sample_code_app.\n");
    ts_s0 = app_timer_get_current_time_ms();
   
	hx_drv_pmu_get_ctrl(PMU_pmu_wakeup_EVT, &wakeup_event);
	hx_drv_pmu_get_ctrl(PMU_pmu_wakeup_EVT1, &wakeup_event1);
    //dbg_printf(DBG_LESS_INFO, "wakeup_event=0x%x,WakeupEvt1=0x%x\n", wakeup_event, wakeup_event1);

#ifdef WE2_DUAL_CORE
    dbg_printf(DBG_LESS_INFO, "CM55M_ENABLE_CM55S \n\n\n");
    hx_drv_scu_set_cm55s_state(SCU_CM55S_STATE_RESET);
    hx_drv_scu_set_cm55s_state(SCU_CM55S_STATE_NORMAL);
    hx_drv_scu_set_CM55S_CPUWAIT(SCU_CM55_CPU_RUN);

    dbg_printf(DBG_LESS_INFO, "app_main start(dual core).\n");
#endif
#ifdef DUAL_RESOLUTION
    app_init(&app_dp_cfg);
#else
    app_init();
#endif
    /* Set DP settings */
    app_dp_get_def_cap_settings(&app_dp_cap_set);
    #ifdef HW55_BGR
    app_dp_cap_set.hw55_path = HW5x5_PATH_BYPASS_5X5;
    //Reserved
    #else
    app_dp_get_def_enc_jpeg_settings(&dp_jpg_enc_settings);
    #endif//#ifdef HW55_BGR
    //ts_s1 = app_timer_get_current_time_ms();
	//dbg_printf(DBG_LESS_INFO, "\033[33m  INIT = %d ms \033[0m\n", ts_s1 - ts_s0);//INIT = 148 ms no initial =38ms
#ifdef LOW_FPS
uint32_t frame_t1 = 0;
uint32_t frame_t2 = 0;
uint32_t frame_period = 0;
uint32_t sleep_period = 1;
#endif
#ifdef DUAL_RESOLUTION
    xprintf("resolution=%d\n", resolution);   
    app_dp_change_resolution(resolution, &app_dp_cfg, &app_dp_cap_set, &dp_jpg_enc_settings);
#endif
    // WATCHDOG_CFG_T wdg_cfg;
    // wdg_cfg.period = 5000;	//2sec
    // wdg_cfg.ctrl = 0;//ctrl//WATCHDOG_CTRL_CPU
    // wdg_cfg.state = 0;//state//WATCHDOG_STATE_DC
    // wdg_cfg.type = 2;//type//Reset
    // hx_drv_watchdog_start (0,&wdg_cfg,NULL);

    while(1)
    {
        uint32_t raw_img_addr = 0, img_width = 0, img_heigh = 0;
        uint32_t jpg_addr = 0, jpg_size = 0;
		//uint32_t ts_s = 0 ,ts_e = 0;
		//uint32_t ts_0 = 0, ts_1 = 0 ,ts_2 = 0, ts_3 = 0, ts_4 = 0;
      
		//ts_s = app_timer_get_current_time_ms();
#ifdef LOW_FPS
        frame_t2 = app_timer_get_current_time_ms();
#endif

#if defined(WE2_SINGLE_CORE)
        app_i2c_cmd_polling(USE_DW_IIC_SLV_0);
#endif
#if defined(UART_PROTOCOL) && defined(WE2_SINGLE_CORE)
        app_uart_cmd_polling(uart_id);
#endif

        /* Capture jpeg and raw image */
        //dbg_printf(DBG_LESS_INFO, "[app_dp_capture_frame]\n");
        //HM0360_stream(1);
        
        /* Capture sensor output to jpeg and raw */
		#ifdef BAYER_SWISP
            app_dp_capture_raw_yuv_frame(&app_dp_cap_set);
		#else
		    app_dp_capture_frame(&app_dp_cap_set);
		#endif//#ifdef BAYER_SWISP
        app_dp_get_frame(&raw_img_addr, &img_width, &img_heigh, &jpg_addr, &jpg_size);
        //dbg_printf(DBG_LESS_INFO, "[app_dp_get_frame] raw_img_addr = 0x%X img_width = %d img_height = %d, jpg_addr = 0x%X, jpg_size = %d\n", raw_img_addr, img_width, img_heigh, jpg_addr, jpg_size);

        //ts_0 = app_timer_get_current_time_ms();
#ifdef BAYER_SWISP//35 ms 
        hx_InvalidateDCache_by_Addr((void *)(raw_img_addr), img_width*img_heigh);
		ApplySWISP_Bayer_helium((uint8_t *)raw_img_addr,img_width,img_heigh);

        #ifdef HW55_BGR//35 ms  
        hx_CleanDCache_by_Addr((volatile void *)raw_img_addr,img_width*img_heigh);
        app_dp_tpg_5x5(&app_dp_cap_set, &wdma3_ch1_startaddr, &wdma3_total_size);
        #else
        #ifdef TFBBPI//95 ms
        ApplyTFBPI_helium((uint8_t *)raw_img_addr, img_width, img_heigh,&helium_yuv420_data);
        memcpy((void *)raw_img_addr, &helium_yuv420_data , img_width*img_heigh*1.5);
        hx_CleanDCache_by_Addr((volatile void *)raw_img_addr,img_width*img_heigh*1.5);
        app_dp_encode_jpeg(&dp_jpg_enc_settings);
        #else
        hx_CleanDCache_by_Addr((volatile void *)raw_img_addr,img_width*img_heigh);
        app_dp_tpg_5x5_encode_jpeg(&app_dp_cap_set,&dp_jpg_enc_settings);
        #endif//#ifdef TFBBPI
        #endif//#ifdef HW55_BGR
#else        
        app_dp_encode_jpeg(&dp_jpg_enc_settings);
#endif //#ifdef BAYER_SWISP
        app_dp_get_frame(&dec_raw_addr,&dec_width,&dec_height,&enc_jpg_addr,&enc_jpg_size);

		//ts_1 = app_timer_get_current_time_ms();
		//dbg_printf(DBG_LESS_INFO, "\033[33m  1.SW ISP() tasks Time = %d ms \033[0m\n", ts_1 - ts_0);			
        /* Send out JPG */
        if (TX_DATA_JPEG == (data_types & TX_DATA_JPEG)) {
            #if defined(SPI_MASTER_SEND) || defined(SPI_SLAVE_SEND)
            if (enc_jpg_addr != 0)
#ifdef SAVE_IMG_IN_FLASH
                if (save_mode == REC_SAVE)
                {
                    pBuffer = enc_jpg_addr;
                    flash_write(CUST_FLASH_Log_Text, pBuffer, enc_jpg_size);
                    xprintf("CSTM_CMD_4>>>>>>>>>>>>>>>>> flash size = %d\n", enc_jpg_size);
                    for (int i = 0; i < 10; i++)    
                        xprintf("write flash %d = %x %x\n", i, pBuffer[i*2], pBuffer[i*2+1]);
                    save_mode = REC_IDLE;    
                }
                else
                    app_spi_write(enc_jpg_addr, enc_jpg_size, DATA_TYPE_JPG); 
#else
                app_spi_write(enc_jpg_addr, enc_jpg_size, DATA_TYPE_JPG);
#endif
            #elif defined(UART_PROTOCOL) && defined(WE2_SINGLE_CORE)
            if (enc_jpg_addr != 0)
                app_uart_tx(enc_jpg_addr, enc_jpg_size, DATA_TYPE_JPG);
            #endif
        }

        /* Send out Un-compressed Image */
        if (TX_DATA_RAW == (data_types & TX_DATA_RAW)) {
            #if defined(SPI_MASTER_SEND) || defined(SPI_SLAVE_SEND)
            if(raw_img_addr != 0)
				app_spi_write(raw_img_addr, img_width*img_heigh, DATA_TYPE_RAW_IMG);
                
            #elif defined(UART_PROTOCOL) && defined(WE2_SINGLE_CORE)
            if(raw_img_addr != 0)
                app_uart_tx(raw_img_addr, img_width*img_heigh, DATA_TYPE_RAW_IMG);
            #endif
        }
		//ts_2 = app_timer_get_current_time_ms();
		//dbg_printf(DBG_LESS_INFO, "\033[33m  2.SPI_SLAVE_JPG tasks Time = %d ms \033[0m\n", ts_2 - ts_1);//41 ms
#ifdef TFLITE_ALGO_ENABLED
        /* Execute Algorithm */
        memset(&algo_result, 0, sizeof(algo_result));
#ifdef MODEL_SW
if (model_execute == MODEL_EXECUTE)
#endif
        app_algo_run(raw_img_addr, img_width, img_heigh, &algo_result);
#endif
		//ts_3 = app_timer_get_current_time_ms();
		//dbg_printf(DBG_LESS_INFO, "\033[33m 3.ALGO tasks Time = %d ms \033[0m\n", ts_3 - ts_2);//39 ms

		
#ifdef TFLITE_ALGO_ENABLED
#ifdef MODEL_SW
        if (model_execute == MODEL_EXECUTE)
#endif
        /* Send out Metadata */
        if (TX_DATA_META == (data_types & TX_DATA_META)) {
            #if defined(SPI_MASTER_SEND) || defined(SPI_SLAVE_SEND)
            app_spi_write((uint32_t)&algo_result, sizeof(algo_result), DATA_TYPE_META_DATA);
            #elif defined(UART_PROTOCOL) && defined(WE2_SINGLE_CORE)
            app_uart_tx((uint32_t)&algo_result, sizeof(algo_result), DATA_TYPE_META_DATA);
            #endif
        }
#endif
        //ts_4 = app_timer_get_current_time_ms();
        //dbg_printf(DBG_LESS_INFO, "\033[33m 4.DATA_META SPI tasks Time = %d ms \033[0m\n", ts_4 - ts_3);//21 ms
		//ts_e = app_timer_get_current_time_ms();
		

	    //dbg_printf(DBG_LESS_INFO, "\033[33m Total Time = %d ms \033[0m\n", ts_e - ts_s);
        //HM0360_stream(0);
        //board_delay_ms(150);

    

#ifdef LOW_FPS
#ifndef PMU_WAKE_PA0
        frame_t1 = app_timer_get_current_time_ms();
        if ((frame_t1 > frame_t2)&&(frame_t2 > 0))
            frame_period = frame_t1 - frame_t2;
        xprintf("\nframe rate = %d t1 = %u t2 = %u frame period =  %u\r\n",frame_rate, frame_t1, frame_t2, frame_period);


        if((frame_period>0)&&(frame_period < (1000/frame_rate)))
        {
            sleep_period = 1000/frame_rate - (frame_period);
        }else{  // Always pmu_sleep, otherwise WDT3
            sleep_period = 1;
        }
#else          
        sleep_period = 0;   // wake up by PA0 only
#endif        
        xprintf("sleep =  %u\r\n",sleep_period);
#endif
#ifdef PD
        if (loop_cnt == 0)
        {
            sensordplib_stop_capture(); 
      
#if defined(HM0360_MIPI) || defined(HM2170_MIPI)
		    app_cisdp_sensor_stop();
       
		    hx_drv_cis_xshutdown_low();
#endif            

		
		    clear_wakeup_evt();
		    clear_all_sysip_int();
		
#if (SLP1_QUICKBOOT == 1)
		    hx_drv_dmac_deinit(USE_HX_DMAC_ALL);
#if defined(SPI_MASTER_SEND)
		    app_spi_m_close(SPI_MST_1);
#endif
#if defined(SPI_SLAVE_SEND)
		    app_spi_s_close();
#endif
#endif

		    ts_s1 = app_timer_get_current_time_ms();
		    dbg_printf(DBG_LESS_INFO, "\033[33m  Total Time = %d ms \033[0m\n", ts_s1 - ts_s0);

		
		    gpio_cfg.act_wakeupCPU_pin_cnt = 0;
    #ifdef PA0_WAKEUP
		    gpio_cfg.wakeupCPU_int_pin[gpio_cfg.act_wakeupCPU_pin_cnt] = HX_AON_GPIO_0;
		    gpio_cfg.act_wakeupCPU_pin_cnt += 1;
    #endif
    #ifdef PA1_WAKEUP
		    gpio_cfg.wakeupCPU_int_pin[gpio_cfg.act_wakeupCPU_pin_cnt] = HX_AON_GPIO_1;
		    gpio_cfg.act_wakeupCPU_pin_cnt += 1;
    #endif
			
		    //app_pmu_enter_sleep2(gpio_cfg, SYS_RTC_MS);
#ifdef LOW_FPS
	        app_pmu_enter_sleep1(gpio_cfg, sleep_period, SLP1_QUICKBOOT);	
#else            
		    app_pmu_enter_sleep1(gpio_cfg, SYS_RTC_MS, SLP1_QUICKBOOT);	
#endif  
        } else {
            loop_cnt --;
        }
#endif
    }

}

#if defined(WE2_SINGLE_CORE)
typedef enum
{
    CSTM_CMD_1 = 0x00,
    CSTM_CMD_2 = 0x01,
    CSTM_CMD_3 = 0x02,
    CSTM_CMD_4 = 0x03,
} CSTM_I2C_CMDS;

/*
* i2c data[0] = I2C_CMD_CSTM_FEATURE_1 (0x81)
* i2c data[1] = CSTM_I2C_CMD (0x00 = CSTM_CMD_1, 0x01 = CSTM_CMD_2, ...)
* i2c data[2] = length of command payload (LSB)
* i2c data[3] = length of command payload (MSB)
* i2c data[4 ~ n] = payload (only present when payload length > 0)
*/
static void priv_i2c_cstm_cmd_handler(uint8_t cmd_id, uint8_t *cmd_payload, uint16_t cmd_payload_len)
{
    dbg_printf(DBG_LESS_INFO, "priv_i2c_cstm_cmd_handler executed. (cmd_id = 0x%02x, cmd_payload_len = %d)\n", cmd_id, cmd_payload_len);

    switch (cmd_id)
    {
        case CSTM_CMD_1:
        {
#ifdef DUAL_RESOLUTION            
            if (cmd_payload[0]==0x55)
            {
                resolution = OUTPUT_VGA;
                xprintf(">>>>>>>>>>>>>>>>>>>Change to VGA\n");

            }
            else if (cmd_payload[0]==0xAA)
            {
                resolution = OUTPUT_VGA;
                xprintf(">>>>>>>>>>>>>>>>>>>Change to QVGA\n");

            }
            else
            xprintf(">>>>>>>>>>>>>>>>>>>Invalid Resolution\n");
#endif
            break;
        }
        case CSTM_CMD_2:
        {
#ifdef LOW_FPS            
            frame_rate = cmd_payload[0];
            xprintf(">>>>>>>>>>>>>>>>>>>frame rate=%d\n", frame_rate);
#endif
            break;
        }
        case CSTM_CMD_3:
        {
#ifdef MODEL_SW            
            model_execute = cmd_payload[0];
            xprintf(">>>>>>>>>>>>>>>>>>>model_execute=%d\n", model_execute);
#endif
            break;
        }
#ifdef SAVE_IMG_IN_FLASH
        case CSTM_CMD_4: 
        {   
            unsigned char *pFlag;

            save_mode = cmd_payload[0];
            if (save_mode == REC_SAVE)  // Write Frame
            {
                xprintf(">>>>>>>>Save Mode == %d\n", save_mode);
            }
            else
            if (save_mode == REC_RECALL)  // Read Frame
            {
                flash_read(CUST_FLASH_Log_Text, &pBuffer, &enc_jpg_size, pFlag);
                xprintf("CSTM_CMD_4>>>>>>>>>>>>>>>>> flash size = %d\n", enc_jpg_size);
                for (int i = 0; i < 10; i++)    
                    xprintf("read flash %d = %x %x\n", i, pBuffer[i*2], pBuffer[i*2+1]);
                enc_jpg_addr = pBuffer;
                app_spi_write(enc_jpg_addr, enc_jpg_size, DATA_TYPE_JPG);
                save_mode = REC_IDLE;
            }
            break;
        }
#endif        
    }
}
#endif

