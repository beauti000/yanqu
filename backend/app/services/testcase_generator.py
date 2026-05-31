from app.services.llm_analyzer import LLMClient
from loguru import logger
import json
from typing import Dict, List
from tenacity import retry, stop_after_attempt, wait_exponential


class TestCaseGenerator:
    """测试用例生成服务"""
    
    def __init__(self):
        # 不再在初始化时创建固定客户端，支持动态切换
        pass
    
    def _get_client(self) -> LLMClient:
        """
        获取LLM客户端（支持动态切换）
        
        Returns:
            LLMClient实例
        """
        return LLMClient()
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    def generate_testcases(self, analysis_result: Dict) -> List[Dict]:
        """
        基于分析结果生成测试用例
        
        Args:
            analysis_result: LLM分析结果
            
        Returns:
            测试用例列表
        """
        prompt = self._build_testcase_prompt(analysis_result)
        
        messages = [
            {
                "role": "system",
                "content": """你是一个资深的游戏测试专家,擅长设计全面、细致的测试用例。
你需要根据功能描述生成各种类型的测试用例,包括:
1. 功能性测试用例 (P0/P1优先级)
2. 边界条件测试用例 (P1/P2优先级)
3. 异常场景测试用例 (P1/P2优先级)
4. 兼容性测试用例 (P2/P3优先级)
5. 性能测试用例 (P2/P3优先级)

每个测试用例必须包含完整的测试步骤和预期结果。"""
            },
            {"role": "user", "content": prompt}
        ]
        
        try:
            # 动态获取客户端，支持模型切换
            client = self._get_client()
            response = client.chat_completion(
                messages=messages,
                temperature=0.5,
                max_tokens=10000,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response)
            testcases = result.get("testcases", [])
            
            # 格式化所有测试用例，统一引号和括号
            formatted_testcases = [self._format_testcase(tc) for tc in testcases]
            
            logger.info(f"成功生成 {len(formatted_testcases)} 个测试用例")
            return formatted_testcases
            
        except Exception as e:
            logger.error(f"测试用例生成失败: {e}")
            raise
    
    def _normalize_text_format(self, text: str) -> str:
        """
        统一文本格式，包括引号、括号等标点符号
        将英文引号和括号转换为中文格式
        """
        if not text:
            return text
        
        # 使用Unicode编码明确指定字符
        # 英文双引号: " (U+0022) -> 中文双引号: " (U+201C) 或 " (U+201D)
        text = text.replace(chr(34), chr(8220))  # " -> "
        
        # 英文单引号: ' (U+0027) -> 中文单引号: ' (U+2018)
        text = text.replace(chr(39), chr(8216))  # ' -> '
        
        # 英文方括号 -> 中文方括号
        text = text.replace('[', '【').replace(']', '】')
        
        # 英文圆括号 -> 中文圆括号
        text = text.replace('(', '（').replace(')', '）')
        
        return text
    
    def _format_testcase(self, testcase: Dict) -> Dict:
        """
        格式化测试用例，统一引号和括号格式
        """
        formatted = testcase.copy()
        
        # 格式化各个文本字段
        if 'name' in formatted:
            formatted['name'] = self._normalize_text_format(formatted['name'])
        if 'precondition' in formatted:
            formatted['precondition'] = self._normalize_text_format(formatted['precondition'])
        if 'steps' in formatted:
            formatted['steps'] = self._normalize_text_format(formatted['steps'])
        if 'expected_result' in formatted:
            formatted['expected_result'] = self._normalize_text_format(formatted['expected_result'])
        
        return formatted
    
    def _extract_module_prefix(self, features: List[Dict]) -> str:
        """从功能点中提取模块前缀"""
        if not features:
            return "TC"
        
        # 获取第一个功能点的名称
        first_feature = features[0].get("name", "")
        
        # 提取前2-3个汉字的拼音首字母
        import re
        # 匹配前3个汉字
        chars = re.findall(r'[\u4e00-\u9fff]', first_feature)[:3]
        
        if len(chars) >= 2:
            # 使用pypinyin获取拼音首字母
            try:
                from pypinyin import lazy_pinyin
                prefix = ''.join([p[0].upper() for p in lazy_pinyin(chars[:2])])
                return prefix
            except ImportError:
                # 如果pypinyin未安装，使用简单的映射
                pinyin_map = {
                    '寻': 'X', '宝': 'B', '图': 'T', '品': 'P', '质': 'Z',
                    '系': 'X', '统': 'T', '星': 'X', '级': 'J', '天': 'T',
                    '机': 'J', '卜': 'B', '算': 'S', '地': 'D', '点': 'D',
                    '奖': 'J', '励': 'L', '积': 'J', '分': 'F', '玩': 'W',
                    '家': 'J', '游': 'Y', '戏': 'X', '功': 'G', '能': 'N'
                }
                prefix = ''.join([pinyin_map.get(c, 'X') for c in chars[:2]])
                return prefix if prefix else "TC"
        
        return "TC"
    
    def _build_testcase_prompt(self, analysis_result: Dict) -> str:
        """构建测试用例生成Prompt"""
        
        features = json.dumps(analysis_result.get("features", []), ensure_ascii=False, indent=2)
        business_rules = json.dumps(analysis_result.get("business_rules", []), ensure_ascii=False, indent=2)
        edge_cases = json.dumps(analysis_result.get("edge_cases", []), ensure_ascii=False, indent=2)
        exception_scenarios = json.dumps(analysis_result.get("exception_scenarios", []), ensure_ascii=False, indent=2)
        user_flows = json.dumps(analysis_result.get("user_flows", []), ensure_ascii=False, indent=2)
        data_requirements = json.dumps(analysis_result.get("data_requirements", []), ensure_ascii=False, indent=2)
        
        # 从功能点中提取模块前缀
        module_prefix = self._extract_module_prefix(analysis_result.get("features", []))
        
        return f"""基于以下游戏策划文档的分析结果，请生成符合游戏测试行业标准的高质量测试用例。

## 功能点
{features}

## 业务规则
{business_rules}

## 边界条件
{edge_cases}

## 异常场景
{exception_scenarios}

## 用户流程
{user_flows}

## 数据要求
{data_requirements}

请以JSON格式返回，格式如下：

{{
  "testcases": [
    {{
      "id": "XB-001",
      "name": "优秀寻宝图显示正确地点",
      "precondition": "玩家拥有'优秀寻宝图'",
      "steps": "1. 打开背包\\n2. 查看'优秀寻宝图'详情",
      "expected_result": "显示地点名称：'青岚浅滩'",
      "priority": "P0",
      "type": "功能测试"
    }}
  ]
}}

## 用例编号规则（重要）
- 格式：[模块前缀]-[三位数字序号]
- 模块前缀：从功能点名称中提取2-3个汉字拼音首字母大写
  - 例如："寻宝图品质系统" → "XB"（寻宝）
  - 例如："寻宝星级系统" → "XJ"（星级）
  - 例如："天机卜算" → "TJ"（天机）
- 序号：从001开始递增
- 示例：XB-001, XB-002, TJ-001, XJ-001

## 用例名称要求
1. 简洁明确，聚焦具体测试场景
2. 格式：[测试对象] + [测试条件/动作] + [预期结果]
3. 避免笼统名称如"寻宝图品质系统测试"
4. **重要：用例名称必须多样化，禁止重复使用相似的名称**
5. 正确示例：
   - "优秀寻宝图显示正确地点"
   - "无双寻宝图通过天机卜算获得"
   - "寻宝并发上限15张拦截"
   - "寻宝结束自动发放奖励"
   - "不同品质对应不同积分"
   - "星级随积分阶梯提升"
   - "离线后寻宝进度保留"
   - "后台配置地点名称热更生效"

## 前置条件要求
1. 具体明确，描述测试所需的精确初始状态
2. 格式：[对象] + [状态描述]
3. **必须使用中文引号""和中文括号【】，禁止使用英文引号''和英文括号[]**
4. 正确示例：
   - "玩家拥有"优秀寻宝图""
   - "玩家已启动15张寻宝图"
   - "玩家初始积分为0"
   - "至少3名玩家同时在线"
   - "后台修改"优秀寻宝图"地点为"新地点X""
   - "玩家拥有足够【天机卜算】次数或资源"

## 测试步骤要求
1. 使用"1. xxx\n2. xxx\n3. xxx"格式，换行分隔
2. 每步简短明确，通常2-5步
3. 描述具体操作动作
4. 正确示例：
   - "1. 打开背包\n2. 查看'优秀寻宝图'详情"
   - "1. 进入【天机卜算】界面\n2. 执行卜算操作"

## 预期结果要求
1. 具体可验证，包含具体数值或状态
2. 格式：[系统行为] + [具体数值/状态]
3. **必须使用中文引号""，禁止使用英文引号''**
4. 正确示例：
   - "显示地点名称："青岚浅滩""
   - "成功获得"无双寻宝图"，品质为"无双""
   - "系统提示"已达最大并发数量"，无法启动"
   - "分别获得100/200/300/500寻宝积分"
   - "奖励中包含"传奇未鉴定珍宝"，且每次使用均稳定获得"
   - "自动弹出奖励界面，积分与随机奖励池物品到账"
   - "星级依次为★→★★→★★★→★★★★→★★★★★，UI实时刷新"

## 优先级划分标准
- **P0**：核心功能、阻塞性问题、主流程
  - 功能测试通常为P0
  - 如：寻宝图使用、奖励发放、星级计算
- **P1**：重要功能、边界条件、配置测试、逻辑测试
  - 边界测试、配置测试、并发测试通常为P1
  - 如：上限拦截、配置变更、多玩家并发
- **P2**：次要功能、异常场景、预留功能
  - 异常测试通常为P2
  - 如：寻宝图过期、极端异常情况

## 测试类型规范（必须与以下完全一致）
- **功能测试**：核心功能正常流程验证
- **逻辑测试**：业务逻辑、数据计算正确性
- **配置测试**：配置变更、热更新验证
- **异常测试**：错误处理、异常情况
- **性能测试**：响应时间、并发性能
- **UI测试**：界面显示、交互反馈

## 生成要求
1. 用例编号必须使用模块前缀格式（如XB-001），禁止使用TS-001
2. 每个功能点至少生成1-2个测试用例
3. 每个业务规则至少生成1个测试用例
4. 每个边界场景至少生成1个测试用例
5. 异常场景单独生成测试用例
6. 确保测试用例可执行、可复现、可验证
7. 预期结果必须包含具体的数值、状态或文本

请确保返回的是有效的JSON格式。"""
    
    def generate_testcases_by_category(
        self,
        analysis_result: Dict,
        category: str
    ) -> List[Dict]:
        """
        按类别生成测试用例
        
        Args:
            analysis_result: 分析结果
            category: 测试类别 (functional/compatibility/performance/security/usability)
            
        Returns:
            该类别的测试用例列表
        """
        all_testcases = self.generate_testcases(analysis_result)
        
        # 过滤指定类别的测试用例
        filtered = [tc for tc in all_testcases if tc.get("category") == category]
        
        logger.info(f"生成 {category} 类别测试用例: {len(filtered)} 个")
        return filtered
    
    def generate_testcases_by_priority(
        self,
        analysis_result: Dict,
        priority: str
    ) -> List[Dict]:
        """
        按优先级生成测试用例
        
        Args:
            analysis_result: 分析结果
            priority: 优先级 (P0/P1/P2/P3)
            
        Returns:
            该优先级的测试用例列表
        """
        all_testcases = self.generate_testcases(analysis_result)
        
        # 过滤指定优先级的测试用例
        filtered = [tc for tc in all_testcases if tc.get("priority") == priority]
        
        logger.info(f"生成 {priority} 优先级测试用例: {len(filtered)} 个")
        return filtered
