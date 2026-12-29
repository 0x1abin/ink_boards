# Reader bring-up · 板级适配范围

[中文板型表](../README_ZH.md) · [English catalog](../README.md) · [Xteink wiring](hardware.md)

本组件提供 20 个板型，编译时按板名选择硬件配置。先核对实物版本，再选板。相同分辨率的板也可能把电源、总线和按键接到完全不同的引脚。

## 接入约定

- 应用尽早调用 `esp_board_manager_init()`，再检查关键句柄。带锁存的板在深睡唤醒时应在释放 GPIO 保持前恢复安全电平。关闭电源、充电策略和深睡由应用管理。
- `epd` 是只读配置。SPI 屏通过 `peripheral_name` 获取总线，不能重复初始化。并口屏按位宽读取 D0–D7 或 D0–D15，以及 CL、LE、SPH、SPV、CKV 等字段。面板驱动、控制器探测、波形和刷新由应用实现。表格的尺寸指帧尺寸。
- 标准 SD 设备名为 `fs_sdcard`，挂载在 `/sdcard`，失败不格式化。共享 SPI 先拉高两个 CS，保证卡已供电，再让卡进入 SPI 模式，最后访问屏幕。应用使用完文件后先关闭文件再卸载卡。M3 的存储例外见表。
- 具有 GT911 的板通过 `lcd_touch` 按需初始化，驱动沿用 BMGR 探测的地址。其他触控使用 `touch` 配置。自定义设备地址为 7 位，BMGR 的 GT911 列表用左移一位的值。自定义触控、I²C 前光、音频、麦克风、电量计、IMU、RTC 等描述供应用驱动读取。未打包屏幕或触控固件。
- `esp_board_manager_init_device_by_name("epd_power")` 可按需启用表中的面板供电设备，停止显示后调用 `esp_board_manager_deinit_device_by_name("epd_power")`。先检查返回码。不同板的自定义配置结构由 BMGR 生成，不应把不同板的结构体相互强转。

## 型号差异与验证重点

| 板名 | 接线、初始化和限制 |
| --- | --- |
| [xteink_x3](../boards/xteink_x3/) | 由应用确认屏幕控制器是 UC8253 还是 UC8279D。BQ27220 与 RTC、IMU 共用 I²C。GPIO13 为 SD 供电。 |
| [xteink_x4](../boards/xteink_x4/) | GPIO13 维持整板供电，GPIO20 检测 USB。C3 的 ADC 电阻梯按原始值判断。 |
| [xteink_x4_pro](../boards/xteink_x4_pro/) | 1 位 SDMMC 低有效供电 GPIO5，GT911 低有效供电 GPIO2，双路前光。 |
| [xteink_x4_classic](../boards/xteink_x4_classic/) | 1 位 SDMMC 供电改为 GPIO6，7 个已映射按键，无 GT911。 |
| [m5paper_v11](../boards/m5paper_v11/) | 经典 ESP32，IT8951 与卡共用 SPI。面板电源 GPIO23 默认低，驱动开启后再通信。GPIO35 为 ADC1_CH7，GPIO36–39 无内部上拉。 |
| [onepage](../boards/onepage/) | C61 的 GPIO27 同时控制 SD 供电和屏幕复位。挂卡前完成复位，挂载期间禁止拉低。前键按校准毫伏判断，电池 ADC1_CH3 复用同一 ADC 单元。GPIO11 低表示 USB 接入。 |
| [eego_a4](../boards/eego_a4/) | 屏与卡分属 SPI2、SPI3。SD 依赖探测 CW2015，确认后将 GPIO6 拉低，无应答时保留高电平。旧版用 GPIO10 分压。GSLX680 需匹配固件，LM3630A 为选配。 |
| [lilygo_t5s3](../boards/lilygo_t5s3/) | ED047TC1 并口。面板驱动需通过 PCA9535 和 TPS65185 管理 OE、VCOM、供电和时序。GPIO46 将未使用的无线模块 CS 置高。 |
| [m5paper_s3](../boards/m5paper_s3/) | 并口屏使用 GPIO45/46 控制 OE 与电源，仅触控导航。关机脉冲参数在 `power_off`，测试程序不会触发。 |
| [m5stack_paper_mono](../boards/m5stack_paper_mono/) | IOE1 探测 0x6F/0x4F，提供 `epd_power`、`touch_power`、`mic_power` 和 SD 依赖。采用源配置的 4 位 SDMMC，首测核对实物 DAT1–3。PM1 按键、看门狗和 PWM 策略由应用设置。 |
| [m5stack_papercolor](../boards/m5stack_papercolor/) | 六色 ED2208，`epd_power` 控制 M5PM1 GPIO0，SD 共享 SPI。ES8311 音频、功放和两颗 RGB LED 有独立配置。 |
| [metalio_eink4](../boards/metalio_eink4/) | 启动时配置 TCA9555 主电源、屏卡供电和触控复位。SD DAT3 保持输入上拉。音量键位于扩展器，普通反初始化不发送关机脉冲。 |
| [murphy_m3](../boards/murphy_m3/) | 416×240 帧映射到 240×416 面板。旧 SD 猜测占用已用于 I²C 和 I²S 的 GPIO13/39/40，保留在 `unverified_sd`，不注册卡设备。 |
| [murphy_m4](../boards/murphy_m4/) | 4 位 SDMMC 供电 GPIO10 低有效。触控供电 GPIO45 低有效，复位与屏幕共享 GPIO7，不能重复驱动。 |
| [picco](../boards/picco/) | GPIO4 维持供电，GPIO0 低有效，共用传感器与卡电源，不能随卸载关闭。触控、滑动开关和双通道前光需在实际批次确认。 |
| [read_pico](../boards/read_pico/) | 小纸 Read Pico，16 位并口 E0470A01。应用负责 CW32L010 启动握手、FCA9555 扩展口及 SY7636A 屏电源控制。[接线与时序](hardware.md#read-pico) |
| [seeed_e1001](../boards/seeed_e1001/) | GPIO21 开启电池分压，GPIO16 开启卡电源。参考卡速 10 MHz，BMGR 0.7.6 只接受枚举，默认降至探测频率。I²C0 复用 USB 数据脚，使用 UART 控制台。 |
| [silkscreen](../boards/silkscreen/) | 仅对应旧 De-Link 配置。GPIO4/5 分别留给屏幕 DC/RST，有冲突的电池和前光记在 `unverified_mux`。与[新版 PCB](https://github.com/iandchasse/silkscreen-pcb/blob/4530931d932cf760c8afc065327d88db94a18671/docs/HARDWARE.md)不同，不能混刷。 |
| [sticky](../boards/sticky/) | 先保持 GPIO45/46，独立 I²C 触控与传感器总线。GPIO47 屏幕电源默认低。GPIO19/20 分配给 PDM 麦克风。 |
| [ws397](../boards/ws397/) | 按需启用 `epd_power` 使 AXP2101 ALDO3 输出 3.3 V。GPIO38 为 PMIC 中断，不能当按键。 |

## 小纸 Read Pico 接入要点

- 使用 USB Serial/JTAG 控制台，UART0 的 GPIO43 和 GPIO44 分别接触摸中断和 TF 卡 D0。默认配置采用 16 MB Flash 和八线 PSRAM。参考固件的 120 MHz 模式依赖特定 Flash 型号，板包沿用常规时序。
- 应用复用 BMGR 的 `i2c_master`，向 `pmu` 发送 `HOST_READY` 并检查电源状态进入 `RUNNING`。PMU 1.0.8 在 `BOOT_WAIT` 等待 15 秒后会记录超时故障，供电继续。单独运行 `board_info` 可能留下这条记录，其他版本需实测。
- FCA9555 的 P0.2、P0.5、P0.6 分别输入 PMU 中断、电源就绪和卡检测信号。P0.7 控制触摸复位，拉低 10 ms、释放后等 50 ms。屏幕下方三个键区由 CST836U 上报坐标，电源键由 PMU 上报。
- 屏幕原始帧为 1216 × 684，参考应用旋转后为 684 × 1216。应用读取每台设备的出厂 VCOM，按[屏电源时序](hardware.md#read-pico)控制扩展口。示例不打开屏电源。

## Evidence and verification

Reference snapshot for pin assignments and variants — [BoardConfig.h](https://github.com/Free-Ink/freeink-sdk/blob/f588436f25c226d4d9e9de53ab042d1871a885ac/libs/hardware/BoardConfig/include/BoardConfig.h), [parallel pin maps and power helpers](https://github.com/Free-Ink/freeink-sdk/tree/f588436f25c226d4d9e9de53ab042d1871a885ac/libs/hardware), [hardware notes](https://github.com/Free-Ink/freeink-sdk/tree/f588436f25c226d4d9e9de53ab042d1871a885ac/docs). These references are independent of the build. See [third-party notices](THIRD_PARTY.md).

CI checks configuration and compilation. No physical units were tested for this port. Before shipping, run the [hardware checklist](hardware.md#validation-checklist), including rail levels on battery, card removal and remount, screen identity and refresh, touch corners, ADC calibration, charger state and sleep current.
