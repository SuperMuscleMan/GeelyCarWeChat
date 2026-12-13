# 构建、测试与来源

各版本目录保留实际源码包中的文件及 README；旧构建是历史记录，不保证在新的工具链或固件上成功。RC3 需要**准确的 RC2 APK**作为输入（见指纹清单）。不要用原始 1.0.9 文件直接作为 RC3 的构建输入。

在 `src/rc3/` 运行历史构建方式：

```sh
python3 build_final.py /path/to/wechat_car_L6_V3_RC2.apk unsigned.apk
python3 test_dex.py unsigned.apk
```

构建出的 unsigned.apk 不是可直接覆盖安装的正式包。使用自己掌控的 Android SDK 签名工具和证书；原证书私钥不在归档中。不同证书通常不能覆盖已安装的 RC2。不要使用来源不明的密钥。`sign_v2.py` 是历史自编签名工具，推荐改用官方 apksigner 验证，不把模拟校验当作 ART 验证。

部分历史构建脚本包含绝对路径、固定输入文件名或外部依赖，原样归档以便研究。它们不是已经工程化的通用一键安装器。Java 原型源文件和测试桩分别位于 `src/adapter-*`，不应将测试桩作为真实微信 SDK 打包。
