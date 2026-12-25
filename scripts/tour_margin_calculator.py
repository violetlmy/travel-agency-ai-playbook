#!/usr/bin/env python3
"""
旅行社阶梯团费报价与单团毛利损益核算器 (MIT Open Source)
Repository: https://github.com/violetlmy/travel-agency-ai-playbook

设计原则：AI / 脚本仅生成「待审草稿 (DRAFT_PENDING_HUMAN_APPROVAL)」，
所有对外报价单与回团财务结算单必须经计调（OP）或财务人工复核确认后方可锁单入账。
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from typing import List


@dataclass
class TourCostModel:
    route_name: str
    days: int
    nights: int
    # 整团固定成本（元/团）：旅游大巴包车、过路停车费、优秀导游服务费等
    vehicle_total: float
    guide_service_total: float
    other_fixed_total: float
    # 人均变动成本（元/人）：住宿（双人标间折算单床）、团餐、首道门票、综合险
    hotel_per_pax: float
    meals_per_pax: float
    tickets_per_pax: float
    insurance_per_pax: float
    single_room_diff: float
    target_margin_rate: float = 0.18


@dataclass
class ExpenseLine:
    category: str
    budget_cny: float
    guide_reported_cny: float
    supplier_billed_cny: float


def calc_tiered_quotes(model: TourCostModel, tiers: List[int]) -> List[dict]:
    fixed_sum = model.vehicle_total + model.guide_service_total + model.other_fixed_total
    var_per_pax = (
        model.hotel_per_pax
        + model.meals_per_pax
        + model.tickets_per_pax
        + model.insurance_per_pax
    )
    results = []
    for pax in tiers:
        if pax <= 0:
            continue
        fixed_per_pax = fixed_sum / pax
        unit_cost = fixed_per_pax + var_per_pax
        suggested_price = round(unit_cost / max(0.05, 1.0 - model.target_margin_rate))
        gross_profit_total = round((suggested_price - unit_cost) * pax, 2)
        results.append(
            {
                "tier_pax": pax,
                "fixed_cost_per_pax": round(fixed_per_pax, 2),
                "variable_cost_per_pax": round(var_per_pax, 2),
                "total_unit_cost": round(unit_cost, 2),
                "suggested_peer_price": suggested_price,
                "single_room_supplement": round(model.single_room_diff, 2),
                "estimated_group_gross_profit": gross_profit_total,
                "estimated_margin_pct": round((suggested_price - unit_cost) / suggested_price * 100, 1),
            }
        )
    return results


def audit_single_group_margin(revenue_cny: float, lines: List[ExpenseLine]) -> dict:
    budget_total = sum(x.budget_cny for x in lines)
    actual_total = sum(max(x.guide_reported_cny, x.supplier_billed_cny) for x in lines)
    anomalies = []
    for item in lines:
        actual = max(item.guide_reported_cny, item.supplier_billed_cny)
        diff = actual - item.budget_cny
        diff_pct = (diff / item.budget_cny * 100.0) if item.budget_cny > 0 else 0.0
        if abs(diff_pct) >= 5.0 or item.guide_reported_cny != item.supplier_billed_cny:
            anomalies.append(
                {
                    "category": item.category,
                    "budget_cny": item.budget_cny,
                    "guide_reported_cny": item.guide_reported_cny,
                    "supplier_billed_cny": item.supplier_billed_cny,
                    "variance_cny": round(diff, 2),
                    "variance_pct": round(diff_pct, 1),
                    "review_note": "导游报账与供应商签单不一致或超预算 >=5%，需计调/财务人工复核水单",
                }
            )

    gross_profit = round(revenue_cny - actual_total, 2)
    margin_pct = round((gross_profit / revenue_cny * 100.0), 2) if revenue_cny > 0 else 0.0
    return {
        "audit_status": "DRAFT_PENDING_HUMAN_APPROVAL",
        "auto_write_ledger": False,
        "group_revenue_cny": round(revenue_cny, 2),
        "planned_cost_cny": round(budget_total, 2),
        "audited_actual_cost_cny": round(actual_total, 2),
        "draft_gross_profit_cny": gross_profit,
        "draft_gross_margin_pct": margin_pct,
        "flagged_items": anomalies,
    }


def build_demo_report() -> dict:
    demo_model = TourCostModel(
        route_name="云南昆明-大理-丽江 6日5晚纯玩品质团（示例虚拟数据）",
        days=6,
        nights=5,
        vehicle_total=5800.0,
        guide_service_total=2400.0,
        other_fixed_total=400.0,
        hotel_per_pax=950.0,
        meals_per_pax=380.0,
        tickets_per_pax=520.0,
        insurance_per_pax=35.0,
        single_room_diff=880.0,
        target_margin_rate=0.18,
    )
    tiers = calc_tiered_quotes(demo_model, [10, 16, 25, 35])
    sample_audit = audit_single_group_margin(
        revenue_cny=51680.0,
        lines=[
            ExpenseLine("37座旅游大巴包车及过路费", 6200.0, 6480.0, 6480.0),
            ExpenseLine("5晚四钻酒店团队用房", 15200.0, 15200.0, 15200.0),
            ExpenseLine("全程团队正餐与特色餐", 6080.0, 6520.0, 6380.0),
            ExpenseLine("景区首道门票与索道套票", 8320.0, 8320.0, 8320.0),
            ExpenseLine("地接导游服务费与带团补贴", 2400.0, 2400.0, 2400.0),
        ],
    )
    return {
        "route_profile": asdict(demo_model),
        "tiered_quote_draft": tiers,
        "post_tour_margin_audit_draft": sample_audit,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="旅行社阶梯报价与单团毛利核算器（草稿态）")
    parser.add_argument("--json", action="store_true", help="输出结构化 JSON 草稿")
    args = parser.parse_args()

    report = build_demo_report()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return

    prof = report["route_profile"]
    print(f"=== 旅行社阶梯报价与单团毛利核算草稿 ===")
    print(f"线路：{prof['route_name']} ({prof['days']}天{prof['nights']}晚)\n")
    print("[1] 阶梯成团人数同行报价草稿（目标毛利率 18%）：")
    for row in report["tiered_quote_draft"]:
        print(
            f"  - {row['tier_pax']:>2}人成团 | 固定分摊 ¥{row['fixed_cost_per_pax']:>6.1f}/人 "
            f"| 单人总成本 ¥{row['total_unit_cost']:>7.1f} | 建议同行价 ¥{row['suggested_peer_price']}/人 "
            f"(单房差 ¥{row['single_room_supplement']:.0f}) | 预估团毛利 ¥{row['estimated_group_gross_profit']:,.0f}"
        )

    aud = report["post_tour_margin_audit_draft"]
    print(f"\n[2] 回团单团毛利损益审计草稿（状态：{aud['audit_status']}）：")
    print(
        f"  - 应收团款：¥{aud['group_revenue_cny']:,.2f} | 计划成本：¥{aud['planned_cost_cny']:,.2f} "
        f"| 核定实支：¥{aud['audited_actual_cost_cny']:,.2f}"
    )
    print(f"  - 单团毛利：¥{aud['draft_gross_profit_cny']:,.2f}（毛利率 {aud['draft_gross_margin_pct']}%）")
    if aud["flagged_items"]:
        print("  - 待计调/财务人工复核异常项：")
        for flg in aud["flagged_items"]:
            print(
                f"    * [{flg['category']}] 预算 ¥{flg['budget_cny']} / 导游报 ¥{flg['guide_reported_cny']} "
                f"/ 签单 ¥{flg['supplier_billed_cny']} (偏差 {flg['variance_pct']}%) -> {flg['review_note']}"
            )


if __name__ == "__main__":
    main()
