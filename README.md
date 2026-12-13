# GeelyCarWeChat

吉利银河 L6 G733 车载微信适配研究（非官方）。RC2 得到实车功能正常的反馈，RC3 最短长按 1350 ms，尚待实车回归；仅限停车 P 挡零车速验证。

| 按键 | 短按 | 长按 |
|---|---|---|
| 星号 119 | 原车 360 全景 | 微信确认 (1,2) |
| 右侧左下角 200082 | 保留原功能 | 微信取消 (1,3) |
| 语音键 200231 | DuerOS | HiCar |

## 最新版本

[V3 RC3 GitHub 预发布与附件](https://github.com/SuperMuscleMan/GeelyCarWeChat/releases/tag/v3.0.0-rc3) · [版本说明与指纹](releases/v3-rc3.md) · [完整历史构建器](src/rc3/README.md)

Release 提供自研源码、校验清单和 Review；不提供未确认分发授权的 APK。原签名安装包留存在个人归档。

## 文档与源码

- [详细折腾记录](docs/research.md) · [个人博客](https://supermuscleman.github.io/#/note/geely-l6-wechat)
- [输入文件指纹](docs/inputs-sha256.tsv)
- [实车关键证据](evidence/verified-excerpts.md)
- [版本记录](CHANGELOG.md)
- [安全限制](SECURITY.md)
- [Java 双键预研核心](src/adapter-dual-calibrated/README.md)
- [L6KeyProbe v0.1 原始源码](src/l6keyprobe/README.md)（历史停车诊断原型，不是 RC3 构建依赖）

Java 预研核心不是实际 APK 内的新增 DEX。已补入原始 DIAG、RC1、RC2、RC3 构建器及回归脚本。使用合法、指纹完全一致的输入 APK；本仓库不含输入 APK、完整私有归档或旧证书的私钥。未核实第三方 APK 分发授权，不分发厂商二进制、私钥或未脱敏原始日志。自研代码尚未选定许可证。
