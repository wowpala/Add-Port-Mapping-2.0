# FortiGate VIP自动化配置工具

## 功能

批量配置多个FortiGate POP节点的VIP、VIP组和防火墙策略。

## 使用流程

### 1. 安装依赖

```powershell
uv sync
```

### 2. 配置文件

复制 `config.json.template` 为 `config.json`，填入 POP 基础设施信息:

```json
{
  "pops": [
    {
      "name": "Beijing",
      "extip": "外部IP",
      "admin_url": "https://管理IP:端口/",
      "api_key": "API密钥",
      "vdom": "root",
      "firewall_policy_id": "策略ID"
    }
  ]
}
```

### 3. 端口映射

复制 `portmapping.csv.sample` 为 `portmapping.csv`，填入租户参数:

- **Tenant Prefix**: 租户前缀（如 T1、T2），只需首行填写
- **各 POP Mapped IP 列**: 对应 POP 的映射 IP，只需首行填写

```csv
Service Port,Protocol,External Port,Mapped Port,Tenant Prefix,Beijing Mapped IP,Shanghai Mapped IP,Guangzhou Mapped IP
IPsec VPN user IKE SAML authentication port,TCP,1056,1001,T1,10.0.x.x,10.0.x.x,10.0.x.x
Wireless controller control channel port,UDP,1071,5246,,,,
...
```

VIP Group 名称由 `{Tenant Prefix}-SASE-services` 自动生成。

### 4. 运行程序

```powershell
uv run python main.py
```

### 5. 选择POP

```
1. Beijing         - x.x.x.x
2. Shanghai        - x.x.x.x
3. Guangzhou       - x.x.x.x
4. 全部POP

请输入要配置的POP编号(多个用逗号分隔,例如: 1,2):
```

- 单个: `1`
- 多个: `1,2`
- 全部: `4`

### 6. 查看结果

```
POP: Beijing
  - VIP创建成功: 6
  - VIP Group创建: ✅ 成功
  - 防火墙策略更新: ✅ 成功
```

## 配置内容

每个POP将配置:

- **6个VIP**: 根据 `portmapping.csv` 生成
- **1个VIP Group**: 包含所有VIP
- **防火墙策略**: 将VIP Group添加到指定策略

## 日志

日志保存在 `logs/fortigate_config_YYYYMMDD_HHMMSS.log`

## 注意事项

- `config.json` 和 `portmapping.csv` 包含敏感信息，不要提交到Git
- 首次使用建议在测试环境验证
- 配置前备份FortiGate配置
