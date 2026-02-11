"""
VIP配置管理模块
"""
import csv
from typing import List, Dict, Any


class VIPManager:
    """VIP配置管理器"""

    def __init__(self, extip: str):
        """
        初始化VIP管理器

        Args:
            extip: 外部IP地址
        """
        self.extip = extip
        self.tenant_prefix = None
        self.mappedip = None
        self.vip_group_name = None
        self.port_mappings = []

    def load_from_csv(self, csv_file: str, pop_name: str):
        """
        从CSV文件加载租户参数和端口映射

        Args:
            csv_file: CSV文件路径
            pop_name: POP名称，用于匹配对应的 Mapped IP 列
        """
        mapped_ip_col = f"{pop_name} Mapped IP"

        with open(csv_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('Service Port'):
                    if self.tenant_prefix is None:
                        self.tenant_prefix = row['Tenant Prefix']
                        self.mappedip = row[mapped_ip_col]
                        self.vip_group_name = f"{self.tenant_prefix}-SASE-services"

                    self.port_mappings.append({
                        'service': row['Service Port'],
                        'protocol': row['Protocol'].lower(),
                        'external_port': row['External Port'],
                        'mapped_port': row['Mapped Port']
                    })

    def generate_vip_name(self, service: str) -> str:
        """
        根据服务名称生成VIP名称

        Args:
            service: 服务描述

        Returns:
            VIP名称
        """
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
                    "range": self.mappedip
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

    def generate_all_vip_configs(self) -> List[Dict[str, Any]]:
        """
        生成所有VIP配置

        Returns:
            VIP配置列表
        """
        return [self.create_vip_config(m) for m in self.port_mappings]

    def create_vip_group_config(self, vip_names: List[str]) -> Dict[str, Any]:
        """
        创建VIP组配置

        Args:
            vip_names: VIP名称列表

        Returns:
            VIP组配置字典
        """
        import uuid

        return {
            "name": self.vip_group_name,
            "uuid": str(uuid.uuid4()),
            "interface": {
                "q_origin_key": "any"
            },
            "color": "0",
            "member": [{"name": name} for name in vip_names]
        }
