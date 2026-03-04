"""
FortiGate VIP自动化配置工具
支持批量配置多个POP的VIP和VIP组
"""
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from fortigate_api import FortiGateAPI
from vip_manager import VIPManager


# 配置日志
def setup_logging():
    """设置日志记录"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"fortigate_config_{timestamp}.log"

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)


def load_config(config_file: str = "config.json") -> Dict[str, Any]:
    """
    加载配置文件

    Args:
        config_file: 配置文件路径

    Returns:
        配置字典
    """
    with open(config_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def select_pops(available_pops: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    交互式选择需要配置的POP

    Args:
        available_pops: 可用的POP列表

    Returns:
        用户选择的POP列表
    """
    print("\n" + "=" * 60)
    print("可用的POP节点:")
    print("=" * 60)

    for idx, pop in enumerate(available_pops, 1):
        print(f"{idx}. {pop['name']:15} - {pop['extip']}")

    print(f"{len(available_pops) + 1}. 全部POP")
    print("=" * 60)

    while True:
        try:
            choices = input("\n请输入要配置的POP编号(多个用逗号分隔,例如: 1,2): ").strip()

            # 解析用户输入
            if not choices:
                print("❌ 输入不能为空,请重新输入")
                continue

            selected_indices = [int(x.strip()) for x in choices.split(',')]

            # 检查是否选择了"全部"
            if (len(available_pops) + 1) in selected_indices:
                print(f"\n✅ 已选择: 全部POP ({len(available_pops)}个)")
                return available_pops

            # 验证输入范围
            if any(idx < 1 or idx > len(available_pops) for idx in selected_indices):
                print(f"❌ 编号超出范围,请输入1-{len(available_pops) + 1}之间的数字")
                continue

            # 返回选中的POP
            selected_pops = [available_pops[idx - 1] for idx in selected_indices]
            pop_names = ", ".join([pop['name'] for pop in selected_pops])
            print(f"\n✅ 已选择: {pop_names}")
            return selected_pops

        except ValueError:
            print("❌ 输入格式错误,请输入数字,多个用逗号分隔")
        except KeyboardInterrupt:
            print("\n\n⚠️  操作已取消")
            exit(0)


def configure_pop(pop: Dict[str, Any], logger: logging.Logger) -> Dict[str, Any]:
    """
    配置单个POP

    Args:
        pop: POP配置信息
        logger: 日志记录器

    Returns:
        配置结果统计
    """
    pop_name = pop['name']
    logger.info(f"\n{'=' * 60}")
    logger.info(f"开始配置 POP: {pop_name}")
    logger.info(f"{'=' * 60}")

    result = {
        'pop': pop_name,
        'vips_created': 0,
        'vips_failed': 0,
        'policy_updated': False,
        'errors': []
    }

    try:
        # 初始化API客户端
        api = FortiGateAPI(
            admin_url=pop['admin_url'],
            api_key=pop['api_key'],
            vdom=pop['vdom']
        )

        # 初始化VIP管理器
        vip_manager = VIPManager(extip=pop['extip'])
        vip_manager.load_from_csv("portmapping.csv", pop['name'])

        # 生成所有VIP配置
        vip_configs = vip_manager.generate_all_vip_configs()
        logger.info(f"生成了 {len(vip_configs)} 个VIP配置")

        # 创建VIP
        vip_names = []
        for vip_config in vip_configs:
            vip_name = vip_config['name']
            logger.info(f"正在创建 VIP: {vip_name}")

            # 检查VIP是否已存在
            check_vip = api.get_vip(vip_name)
            if check_vip['success'] and check_vip['data'].get('results'):
                error_msg = f"VIP [{vip_name}] 已存在于FortiGate，请先在Web UI中删除后再运行"
                logger.error(f"❌ {error_msg}")
                result['errors'].append(error_msg)
                result['vips_failed'] += 1
                logger.error("⚠️  终止执行 due to existing VIP")
                return result  # 终止执行

            response = api.create_vip(vip_config)
            if response['success']:
                logger.info(f"✅ VIP创建成功: {vip_name}")
                result['vips_created'] += 1
                vip_names.append(vip_name)
            else:
                logger.error(f"❌ VIP创建失败: {vip_name} - {response.get('error', 'Unknown error')}")
                result['vips_failed'] += 1
                result['errors'].append(f"VIP {vip_name}: {response.get('error', 'Unknown error')}")
                logger.error("⚠️  终止执行 due to VIP creation failure")
                return result  # 终止执行
        # 创建直接容纳这些 VIP 的防火墙策略
        if vip_names:
            logger.info(f"\n配置防火墙策略...")
            tenant_prefix = vip_manager.tenant_prefix

            # 动态生成 policyid
            # 假设前缀为 T001，则生成 1001；T002 -> 1002
            try:
                # 提取前缀中的数字部分
                num_part = ''.join(filter(str.isdigit, tenant_prefix))
                if not num_part:
                    policy_id = 1000  # 提供一个默认的回退值
                else:
                    policy_id = 1000 + int(num_part)
            except Exception as e:
                logger.warning(f"无法从前缀 {tenant_prefix} 解析数字，使用备用策略ID 9999: {e}")
                policy_id = 9999

            policy_name = f"{tenant_prefix}-Ingress"
            logger.info(f"正在创建防火墙策略 ID: {policy_id}, 名称: {policy_name}")

            # 构造目标地址列表
            dstaddr = [{"name": name} for name in vip_names if name]

            policy_config = {
                "policyid": policy_id,
                "name": policy_name,
                "status": "enable",
                "srcintf": [{"name": "Underlay"}],  # 修正了拼写 Underly -> Underlay
                "dstintf": [{"name": "Ingress"}],
                "action": "accept",
                "srcaddr": [{"name": "all"}],
                "dstaddr": dstaddr,
                "schedule": "always",
                "service": [{"name": "ALL"}],
                "logtraffic": "all",
                "nat": "disable",
            }

            # 检查策略是否存在，如果存在则报错
            check_response = api.get_firewall_policy(str(policy_id))
            if check_response['success'] and check_response['data'].get('results'):
                error_msg = f"防火墙策略 [{policy_name}, ID: {policy_id}] 已存在于FortiGate，请先在Web UI中删除后再运行"
                logger.error(f"❌ {error_msg}")
                result['errors'].append(error_msg)
                result['policy_updated'] = False
                logger.error("⚠️  终止执行 due to existing policy")
                return result  # 终止执行

            # 策略不存在，执行创建
            logger.info(f"策略 {policy_id} 不存在，正在创建...")
            policy_response = api.create_firewall_policy(policy_config)

            if policy_response['success']:
                logger.info(f"✅ 防火墙策略 {policy_id} 配置成功")
                result['policy_updated'] = True

                # 将策略移动到 policy 6 之前
                logger.info(f"正在将策略 {policy_id} 移动到策略 6 之前...")
                move_response = api.move_firewall_policy(str(policy_id), "6", "before")
                if move_response['success']:
                    logger.info(f"✅ 策略 {policy_id} 已移动到策略 6 之前")
                else:
                    logger.warning(f"⚠️  策略 {policy_id} 移动失败: {move_response.get('error', 'Unknown error')}")
            else:
                logger.error(f"❌ 防火墙策略 {policy_id} 配置失败: {policy_response.get('error', 'Unknown error')}")
                result['policy_updated'] = False
                result['errors'].append(f"Policy {policy_id}: {policy_response.get('error', 'Unknown error')}")

    except Exception as e:
        logger.error(f"❌ 配置 {pop_name} 时发生异常: {str(e)}")
        result['errors'].append(f"Exception: {str(e)}")

    return result


def print_summary(results: List[Dict[str, Any]], logger: logging.Logger):
    """
    打印配置结果汇总

    Args:
        results: 配置结果列表
        logger: 日志记录器
    """
    logger.info(f"\n\n{'=' * 60}")
    logger.info("配置结果汇总")
    logger.info(f"{'=' * 60}\n")

    total_vips = 0
    total_failed = 0
    total_policies = 0

    for result in results:
        logger.info(f"POP: {result['pop']}")
        logger.info(f"  - VIP创建成功: {result['vips_created']}")
        logger.info(f"  - VIP创建失败: {result['vips_failed']}")

        # 防火墙策略更新状态
        policy_status = result.get('policy_updated', False)
        if policy_status == True:
            logger.info(f"  - 防火墙策略: ✅ 成功")
        elif policy_status == False:
            logger.info(f"  - 防火墙策略: ❌ 失败")

        if result['errors']:
            logger.info(f"  - 错误信息:")
            for error in result['errors']:
                logger.info(f"    • {error}")

        logger.info("")

        total_vips += result['vips_created']
        total_failed += result['vips_failed']
        if result.get('policy_updated') == True:
            total_policies += 1

    logger.info(f"{'=' * 60}")
    logger.info(f"总计: VIP成功 {total_vips}, VIP失败 {total_failed}, 策略成功 {total_policies}/{len(results)}")
    logger.info(f"{'=' * 60}\n")


def main():
    """主函数"""
    logger = setup_logging()

    print("\n" + "=" * 60)
    print("FortiGate VIP自动化配置工具")
    print("=" * 60)

    try:
        # 加载配置
        config = load_config()
        logger.info("配置文件加载成功")

        # 交互式选择POP
        selected_pops = select_pops(config['pops'])

        # 确认开始配置
        print(f"\n📋 即将配置 {len(selected_pops)} 个POP节点")
        print(f"📋 每个POP将创建 VIP 和对应的防火墙策略")
        print(f"📋 日志文件保存在 logs/ 目录\n")

        # 批量配置
        results = []
        for pop in selected_pops:
            result = configure_pop(pop, logger)
            results.append(result)

        # 打印汇总
        print_summary(results, logger)

        print("\n✅ 配置完成!")

    except FileNotFoundError as e:
        logger.error(f"❌ 文件未找到: {e}")
        print(f"\n❌ 错误: 文件未找到 - {e}")
    except json.JSONDecodeError as e:
        logger.error(f"❌ 配置文件格式错误: {e}")
        print(f"\n❌ 错误: 配置文件格式错误 - {e}")
    except KeyboardInterrupt:
        logger.warning("\n⚠️  用户中断操作")
        print("\n\n⚠️  操作已取消")
    except Exception as e:
        logger.error(f"❌ 发生未知错误: {e}", exc_info=True)
        print(f"\n❌ 错误: {e}")


if __name__ == "__main__":
    main()
