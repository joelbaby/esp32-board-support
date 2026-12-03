#pragma once
#include <functional>
#include <vector>
#include <cassert>
#include <cstdint>
using esp_err_t=int;
constexpr int ESP_OK=0,I2C_NUM_0=0,I2C_CLK_SRC_DEFAULT=0;
enum gpio_num_t {GPIO_NUM_NC=-1,GPIO_NUM_0=0,GPIO_NUM_1=1,GPIO_NUM_2=2,GPIO_NUM_3=3,
 GPIO_NUM_4=4,GPIO_NUM_5=5,GPIO_NUM_6=6,GPIO_NUM_7=7,GPIO_NUM_8=8,GPIO_NUM_9=9,
 GPIO_NUM_10=10,GPIO_NUM_20=20,GPIO_NUM_21=21};
namespace fake {
 inline int failure=0, provision=0,toggles=0,long_ms=0, recovered=0;
 inline std::function<void()> click,long_press;
 inline std::vector<int> codec;
 inline std::vector<int> events;
}
struct i2c_master_bus_config_t {
 int i2c_port;gpio_num_t sda_io_num,scl_io_num;int clk_source,glitch_ignore_cnt,
 intr_priority,trans_queue_depth;struct {int enable_internal_pullup;} flags;
};
using i2c_master_bus_handle_t=void*;
using esp_lcd_panel_io_handle_t=void*;
using esp_lcd_panel_handle_t=void*;
struct esp_lcd_panel_io_i2c_config_t {
 int dev_addr,scl_speed_hz,control_phase_bytes,dc_bit_offset,lcd_cmd_bits,lcd_param_bits;
 void* on_color_trans_done;void* user_ctx;struct {int dc_low_on_data,disable_control_phase;} flags;
};
struct esp_lcd_panel_ssd1306_config_t {int height;};
struct esp_lcd_panel_dev_config_t {int reset_gpio_num,bits_per_pixel;void* vendor_config;};
inline int i2c_new_master_bus(const i2c_master_bus_config_t* c,void** h) {
 assert(c->sda_io_num==20&&c->scl_io_num==10);*h=(void*)1;return fake::failure==1?1:0;
}
inline int esp_lcd_new_panel_io_i2c(void*,const esp_lcd_panel_io_i2c_config_t* c,void** h) {
 assert(c->dev_addr==0x3c&&c->scl_speed_hz==400000);*h=(void*)2;return fake::failure==2?1:0;
}
inline int esp_lcd_new_panel_ssd1306(void*,const esp_lcd_panel_dev_config_t* c,void** h) {
 assert(static_cast<esp_lcd_panel_ssd1306_config_t*>(c->vendor_config)->height==64);
 *h=(void*)3;return fake::failure==3?1:0;
}
inline int esp_lcd_panel_reset(void*) {return fake::failure==4?1:0;}
inline int esp_lcd_panel_init(void*) {return fake::failure==5?1:0;}
inline int esp_lcd_panel_invert_color(void*,bool b) {assert(!b);return fake::failure==6?1:0;}
inline int esp_lcd_panel_disp_on_off(void*,bool b) {assert(b);return fake::failure==7?1:0;}
inline const char* esp_err_to_name(int) {return "simulated";}
#define ESP_LOGW(...) ((void)0)
#define ESP_LOGI(...) ((void)0)
class Display {public:virtual ~Display()=default;virtual bool Present()const{return true;}};
class NoDisplay:public Display {public:bool Present()const override{return false;}};
class OledDisplay:public Display {
public:
 OledDisplay(void*,void*,int w,int h,bool x,bool y){assert(w==128&&h==64&&!x&&!y);}
 bool IsInitialized()const{return fake::failure!=8;}
};
class AudioCodec {public:virtual ~AudioCodec()=default;};
class NoAudioCodecDuplex:public AudioCodec {
public:NoAudioCodecDuplex(int in,int out,int b,int w,int d,int m) {
 fake::codec={in,out,b,w,d,m};
}};
class WifiBoard {
public:
 virtual AudioCodec* GetAudioCodec()=0;
 virtual Display* GetDisplay()=0;
 void EnterWifiConfigMode(){++fake::provision;}
};
constexpr int kDeviceStateStarting=0;
class Application {
public:
 int state=1;
 static Application& GetInstance(){static Application app;return app;}
 int GetDeviceState(){return state;}
 void ToggleChatState(){++fake::toggles;fake::events.push_back(2);}
};
class Button {
public:
 Button(gpio_num_t pin,bool high=false,uint16_t ms=0){assert(pin==9&&!high);fake::long_ms=ms;}
 void OnClick(std::function<void()> f){fake::click=std::move(f);}
 void OnLongPress(std::function<void()> f){fake::long_press=std::move(f);}
};
#define DECLARE_BOARD(type)
