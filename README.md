# FortiGate VIP自动化配置工具

## 功能简介

这是一个用于批量配置FortiGate防火墙VIP和VIP组的自动化工具。支持:

- 🎯 **交互式POP选择**: 运行时从配置文件中选择需要配置的POP节点
- 🚀 **批量配置**: 一次性配置多个POP的VIP和VIP组
- 📊 **端口映射管理**: 从CSV文件读取端口映射关系
- 📝 **详细日志**: 记录所有操作和错误信息
- ✅ **结果汇总**: 配置完成后显示详细统计

## 文件结构

```
Add-Port-Mapping/
├── config.json              # POP配置文件(包含敏感信息)
├── portmapping.csv          # 端口映射关系
├── main.py                  # 主程序入口
├── fortigate_api.py         # FortiGate API客户端
├── vip_manager.py           # VIP配置管理
├── requirements.txt         # Python依赖包
├── README.md                # 使用说明
└── logs/                    # 日志目录(自动创建)
```

## 安装依赖

```powershell
pip install -r requirements.txt
```

## 配置文件说明

### 1. config.json

包含所有POP的连接信息和配置参数:

```json
{
  "pops": [
    {
      "name": "Beijing",
      "extip": "x.x.x.x",           # 外部IP地址
      "admin_url": "https://y.y.y.y:10333",  # FortiGate管理URL
      "api_key": "sk-xxxxxx",       # API密钥
      "vdom": "root"                # Virtual Domain
    }
  ],
  "vip_group_name": "T1-SASE-services",  # VIP组名称
  "tenant_prefix": "T1"                   # 租户前缀
}
```

**⚠️ 重要**: 请填写真实的IP地址和API密钥

### 2. portmapping.csv

端口映射关系文件,格式如下:

```csv
Service Port,Protocol,External Port,Mapped Port
IPsec VPN user IKE SAML authentication port,TCP,1076,1001
Wireless controller control channel port,UDP,1091,5246
...
```

## 使用方法

### 1. 修改配置文件

编辑 `config.json`,填入真实的POP信息:
- `extip`: 外部IP地址
- `admin_url`: FortiGate管理界面URL
- `api_key`: API密钥(从FortiGate获取)

### 2. 运行程序

```powershell
python main.py
```

### 3. 交互式选择POP

程序会显示所有可用的POP列表:

```
============================================================
可用的POP节点:
============================================================
1. Beijing         - x.x.x.x
2. Shanghai        - x.x.x.x
3. Guangzhou       - x.x.x.x
4. 全部POP
============================================================

请输入要配置的POP编号(多个用逗号分隔,例如: 1,2):
```

**输入示例**:
- 只配置Beijing: `1`
- 配置Beijing和Shanghai: `1,2`
- 配置所有POP: `4` 或 `1,2,3`

### 4. 确认并开始配置

程序会显示配置预览并等待确认:

```
📋 即将配置 2 个POP节点
📋 每个POP将创建 6 个VIP和 1 个VIP Group
📋 日志文件保存在 logs/ 目录

按Enter键开始配置...
```

### 5. 查看配置结果

配置完成后会显示汇总信息:

```
============================================================
配置结果汇总
============================================================

POP: Beijing
  - VIP创建成功: 6
  - VIP创建失败: 0
  - VIP Group创建: ✅ 成功

POP: Shanghai
  - VIP创建成功: 6
  - VIP创建失败: 0
  - VIP Group创建: ✅ 成功

============================================================
总计: VIP成功 12, VIP失败 0, VIP Group成功 2/2
============================================================
```

## VIP命名规则

程序会根据端口映射CSV中的服务名称自动生成VIP名称:

| 服务描述 | 生成的VIP名称 |
|---------|--------------|
| IPsec VPN user IKE SAML authentication port | T1-IKE-SAML |
| Wireless controller control channel port | T1-FAP-control |
| Wireless controller data channel port | T1-FAP-data |
| IKE/IPsec traffic UDP port | T1-IPSec-UDP |
| IKE/IPsec traffic TCP port | T1-IPSec-TCP |
| SWG incoming HTTP port | T1-SWG-incoming-HTTP |

其中 `T1` 是在 `config.json` 中配置的 `tenant_prefix`

## 日志文件

每次运行都会在 `logs/` 目录下生成带时间戳的日志文件:

```
logs/fortigate_config_20260107_143025.log
```

日志包含:
- 所有API调用详情
- 成功/失败的操作记录
- 错误信息和异常堆栈

## API接口说明

### 创建VIP

```
POST /api/v2/cmdb/firewall/vip
```

### 创建VIP组

```
POST /api/v2/cmdb/firewall/vipgrp
```

## 故障排查

### 1. API调用失败

检查:
- API密钥是否正确
- FortiGate管理URL是否可访问
- 网络连接是否正常

### 2. VIP创建失败

可能原因:
- VIP名称已存在
- 外部IP地址不正确
- 端口冲突

### 3. 依赖包安装失败

使用国内镜像:
```powershell
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 注意事项

⚠️ **安全提示**:
- `config.json` 包含敏感信息,请勿提交到版本控制系统
- 建议添加到 `.gitignore`
- 保管好API密钥

⚠️ **操作提示**:
- 首次使用建议先在测试环境验证
- 确保有足够的权限执行API操作
- 配置前备份现有FortiGate配置

## 技术支持

如有问题,请查看日志文件或联系管理员。

---

**版本**: 1.0.0
**更新日期**: 2026-01-07
