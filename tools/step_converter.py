#!/usr/bin/env python3
import re


class StepConverter:
    ACTION_PATTERNS = {
        "点击": "click",
        "输入": "set_text",
        "填写": "set_text",
        "选择": "select",
        "滑动": "swipe",
        "上滑": "swipe_up",
        "下滑": "swipe_down",
        "左滑": "swipe_left",
        "右滑": "swipe_right",
        "等待": "sleep",
        "启动": "start_app",
        "停止": "stop_app",
        "截图": "snapshot",
        "验证": "assert",
        "检查": "assert",
        "滚动": "scroll",
        "长按": "long_click",
        "返回": "back",
        "确认": "confirm",
        "取消": "cancel",
        "退出": "quit",
    }

    ELEMENT_PATTERNS = [
        r'"([^"]+)"按钮',
        r'"([^"]+)"',
        r"\"([^\"]+)\"",
    ]

    def __init__(self):
        self.steps = []
        self.script_lines = []

    def convert(self, steps_text):
        self.steps = self.parse_steps(steps_text)
        self.script_lines = self.generate_script()
        return self

    def parse_steps(self, text):
        lines = text.strip().split("\n")
        steps = []

        for line in lines:
            line = line.strip()
            if not line:
                continue

            step_num = None
            step_content = line

            match = re.match(r"^(\d+)[.、]\s*(.+)", line)
            if match:
                step_num = int(match.group(1))
                step_content = match.group(2)

            steps.append(
                {
                    "number": step_num,
                    "content": step_content,
                    "action": self.extract_action(step_content),
                    "element": self.extract_element(step_content),
                    "value": self.extract_value(step_content),
                }
            )

        return steps

    def extract_action(self, text):
        for keyword, action in self.ACTION_PATTERNS.items():
            if keyword in text:
                return action
        return "unknown"

    def extract_element(self, text):
        for pattern in self.ELEMENT_PATTERNS:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def extract_value(self, text):
        value_patterns = [
            r'输入[为是]"?([^"]+)"?',
            r'填写"?([^"]+)"?',
            r'选择"?([^"]+)"?',
            r'点击"?([^"]+)"?',
        ]

        for pattern in value_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def generate_script(self):
        lines = [
            "# -*- encoding=utf-8 -*-",
            '"""自动生成的测试脚本"""',
            "",
            "from airtest.core.api import *",
            "",
            "auto_setup(__file__)",
            "",
            "",
            "def test_flow():",
        ]

        for step in self.steps:
            lines.append(self.step_to_code(step))

        lines.append("")
        lines.append('if __name__ == "__main__":')
        lines.append("    test_flow()")

        return lines

    def step_to_code(self, step):
        action = step["action"]
        element = step["element"]
        value = step["value"]
        content = step["content"]

        comment = f"    # {step['number']}. {content}"

        if action == "click":
            if element:
                code = f'    poco("{element}").click()'
            else:
                code = "    # TODO: 添加点击元素"

        elif action == "set_text":
            if element and value:
                code = f'    poco("{element}").set_text("{value}")'
            elif value:
                code = f'    text("{value}")'
            else:
                code = "    # TODO: 添加输入内容"

        elif action == "sleep":
            code = f"    sleep({value or 1})"

        elif action == "start_app":
            code = f'    start_app("{value or "com.example.app"}")'

        elif action == "stop_app":
            code = f'    stop_app("{value or "com.example.app"}")'

        elif action == "swipe":
            code = "    swipe([500, 1000], [500, 500])"

        elif action == "assert":
            if element:
                code = f'    assert poco("{element}").exists(), "{element}不存在"'
            else:
                code = "    # TODO: 添加断言"

        elif action == "back":
            code = "    keyevent('BACK')"

        else:
            code = f"    # TODO: 实现 {action}"

        return f"{comment}\n    {code}"

    def get_script(self):
        return "\n".join(self.script_lines)

    def export(self, filename):
        with open(filename, "w", encoding="utf-8") as f:
            f.write(self.get_script())


if __name__ == "__main__":
    converter = StepConverter()

    sample_steps = """
1. 启动APP
2. 点击"我的"Tab
3. 点击"设置"
4. 点击"退出登录"
5. 确认退出
"""

    result = converter.convert(sample_steps)
    print(result.get_script())
