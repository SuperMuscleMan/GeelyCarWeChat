# 技术档案 V0.29 · RC3 发布归档

日期：2026-12-13。沿用 [V0.28](archive-v0.28.md) 技术结论，未更改 APK、功能代码或安全检查。

- [GitHub 预发布](https://github.com/SuperMuscleMan/GeelyCarWeChat/releases/tag/v3.0.0-rc3) 仅提供自研源码、Review 与校验清单。
- 从保存的公开准备包找回历史构建器、签名工具和测试源码。DIAG、RC1、RC2、RC3 独立源码包与准备包中的对应文件字节一致。保留历史工具，不等同于可对所有固件一键安装。
- 原始输入和产物共 11 个 APK 的字节数、SHA-256 与 [登记清单](inputs-sha256.tsv) 全部一致，并通过 ZIP CRC。RC3 APK 原文件未重打包或重签。
- RC2、RC3 在 Android 11（API 30）v2 签名验证通过，且证书相同。[原件验证记录](../tests/rc3-artifact-verification.txt)
- 原 RC3 DEX 的 70 项模拟测试通过，不等同于 ART 或实车测试。RC2 有实车功能正常反馈，RC3 没有实车验收；仅限 P 挡、零车速停车验证。
- 没有核实第三方 APK 的公开分发授权，因此不提供公开 APK 下载。原始日志、私钥、凭证不上传。未找到原名完整私有归档 ZIP；不能将此次整理的备份称为历史原件。
