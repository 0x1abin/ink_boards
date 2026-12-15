# Board inspection · 板型检查

Use ESP-IDF 5.5.4 and choose the exact reader before building. The example uses BMGR 0.7.6. In a checkout the manifest overrides the Registry dependency with the local pack.

激活 ESP-IDF 5.5.4，在本示例目录下执行以下命令。请替换为实物对应的板名。

```sh
python -m pip install esp-bmgr-assist==0.8.4
export IDF_TARGET=esp32c3
idf.py bmgr -l
idf.py bmgr -b xteink_x4
idf.py build
```

If the pack is missing from a downloaded example, resolve the Registry dependency with `idf.py -B build-bootstrap -D SDKCONFIG=build-bootstrap/sdkconfig reconfigure` before listing boards. Set `IDF_TARGET` to match the selected board. 从 Registry 下载示例后，若选板列表中没有目标板型，先用上述命令解析依赖。芯片类型必须与板型匹配。

At startup the example initializes board power and peripherals, sets SPI chip selects idle where applicable, and logs the board, bus, frame dimensions and candidate controllers. C3 profiles also log two raw ADC readings. The example does not mount storage, identify a panel or refresh the display.

示例会执行板级上电和外设初始化。输出的候选控制器来自配置，仍需实物确认。C3 还会打印两组按键原始值。示例不挂载存储、不探屏、不刷新。切换板型前先核对电源接线，重新选板后再构建。
