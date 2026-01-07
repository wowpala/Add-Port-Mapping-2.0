"""
FortiGate API客户端模块
"""
import requests
import urllib3
from typing import Dict, Any

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class FortiGateAPI:
    """FortiGate API客户端"""

    def __init__(self, admin_url: str, api_key: str, vdom: str = "root"):
        """
        初始化FortiGate API客户端

        Args:
            admin_url: FortiGate管理URL (例如: https://x.x.x.x:10333)
            api_key: API密钥
            vdom: Virtual Domain名称,默认为root
        """
        self.admin_url = admin_url.rstrip('/')
        self.api_key = api_key
        self.vdom = vdom
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        })
        self.session.verify = False  # 跳过SSL证书验证

    def create_vip(self, vip_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建VIP配置

        Args:
            vip_data: VIP配置数据

        Returns:
            API响应结果
        """
        url = f"{self.admin_url}/api/v2/cmdb/firewall/vip"
        params = {
            "datasource": 1,
            "with_meta": 1,
            "vdom": self.vdom
        }

        try:
            response = self.session.post(url, json=vip_data, params=params, timeout=30)
            response.raise_for_status()
            return {
                'success': True,
                'status_code': response.status_code,
                'data': response.json()
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': str(e),
                'status_code': getattr(e.response, 'status_code', None) if hasattr(e, 'response') else None
            }

    def create_vip_group(self, vipgrp_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建VIP组配置

        Args:
            vipgrp_data: VIP组配置数据

        Returns:
            API响应结果
        """
        url = f"{self.admin_url}/api/v2/cmdb/firewall/vipgrp"
        params = {
            "datasource": 1,
            "vdom": self.vdom
        }

        try:
            response = self.session.post(url, json=vipgrp_data, params=params, timeout=30)
            response.raise_for_status()
            return {
                'success': True,
                'status_code': response.status_code,
                'data': response.json()
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': str(e),
                'status_code': getattr(e.response, 'status_code', None) if hasattr(e, 'response') else None
            }

    def get_vip(self, vip_name: str) -> Dict[str, Any]:
        """
        查询VIP配置

        Args:
            vip_name: VIP名称

        Returns:
            API响应结果
        """
        url = f"{self.admin_url}/api/v2/cmdb/firewall/vip/{vip_name}"
        params = {"vdom": self.vdom}

        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return {
                'success': True,
                'status_code': response.status_code,
                'data': response.json()
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': str(e),
                'status_code': getattr(e.response, 'status_code', None) if hasattr(e, 'response') else None
            }
