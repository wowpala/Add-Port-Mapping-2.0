"""
VIP配置管理模块
"""
import csv
from typing import List, Dict, Any


class VIPManager:
    """VIP配置管理器"""

    def __init__(self, tenant_prefix: str, extip: str, mappedip_base: str = "10.0.7.5"):
        """
        初始化VIP管理器

        Args:
            tenant_prefix: 租户前缀 (例如: T1)
            extip: 外部IP地址
            mappedip_base: 映射IP基地址
        """
        self.tenant_prefix = tenant_prefix
        self.extip = extip
        self.mappedip_base = mappedip_base

    def read_port_mappings(self, csv_file: str) -> List[Dict[str, Any]]:
        """
        读取端口映射CSV文件

        Args:
            csv_file: CSV文件路径

        Returns:
            端口映射列表
        """
        mappings = []
        with open(csv_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('Service Port'):  # 跳过空行
                    mappings.append({
                        'service': row['Service Port'],
                        'protocol': row['Protocol'].lower(),
                        'external_port': row['External Port'],
                        'mapped_port': row['Mapped Port']
                    })
        return mappings

    def generate_vip_name(self, service: str) -> str:
        """
        根据服务名称生成VIP名称

        Args:
            service: 服务描述

        Returns:
            VIP名称
        """
        # 映射服务名称到VIP名称
        service_map = {
            'IPsec VPN user IKE SAML authentication port': 'IKE-SAML',
            'Wireless controller control channel port': 'FAP-control',
            'Wireless controller data channel port': 'FAP-data',
            'IKE/IPsec traffic UDP port': 'IPSec-UDP',
            'IKE/IPsec traffic TCP port': 'IPSec-TCP',
            'SWG incoming HTTP port': 'SWG-incoming-HTTP'
        }

        vip_suffix = service_map.get(service, service.replace(' ', '-'))
        return f"{self.tenant_prefix}-{vip_suffix}"

    def create_vip_config(self, mapping: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建单个VIP配置

        Args:
            mapping: 端口映射信息

        Returns:
            VIP配置字典
        """
        vip_name = self.generate_vip_name(mapping['service'])

        return {
            "name": vip_name,
            "extip": self.extip,
            "mappedip": [
                {
                    "range": self.mappedip_base
                }
            ],
            "extintf": {
                "q_origin_key": "any"
            },
            "portforward": "enable",
            "protocol": mapping['protocol'],
            "extport": mapping['external_port'],
            "mappedport": mapping['mapped_port'],
            "ipv6-mappedport": ""
        }

    def generate_all_vip_configs(self, csv_file: str) -> List[Dict[str, Any]]:
        """
        生成所有VIP配置

        Args:
            csv_file: CSV文件路径

        Returns:
            VIP配置列表
        """
        mappings = self.read_port_mappings(csv_file)
        return [self.create_vip_config(m) for m in mappings]

    def create_vip_group_config(self, vip_names: List[str], group_name: str) -> Dict[str, Any]:
        """
        创建VIP组配置

        Args:
            vip_names: VIP名称列表
            group_name: VIP组名称

        Returns:
            VIP组配置字典
        """
        import uuid

        return {
            "name": group_name,
            "uuid": str(uuid.uuid4()),
            "interface": {
                "q_origin_key": "any"
            },
            "color": "0",
            "member": [{"name": name} for name in vip_names]
        }
