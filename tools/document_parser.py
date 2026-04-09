#!/usr/bin/env python3
import re
import json
from datetime import datetime


class DocumentParser:
    def __init__(self):
        self.functions = []
        self.test_cases = []

    def parse(self, content):
        if content.endswith(".pdf"):
            return self.parse_pdf(content)
        elif content.endswith(".docx"):
            return self.parse_docx(content)
        elif content.endswith(".md") or content.endswith(".txt"):
            return self.parse_text(content)
        return {"error": "不支持的文件格式"}

    def parse_text(self, text):
        lines = text.strip().split("\n")
        current_function = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            if self.is_function_header(line):
                if current_function:
                    self.functions.append(current_function)
                current_function = {
                    "name": self.extract_function_name(line),
                    "description": "",
                    "steps": [],
                    "test_cases": [],
                }
            elif current_function and line[0].isdigit():
                current_function["steps"].append(line)

        if current_function:
            self.functions.append(current_function)

        self.generate_test_cases()

        return {
            "functions": self.functions,
            "test_cases": self.test_cases,
            "script": self.generate_script(),
        }

    def is_function_header(self, line):
        patterns = [r"^\d+[.、].*功能", r"^功能[：:]", r"^#{1,3}\s+\w+", r"^\[.*\]$"]
        return any(re.match(p, line) for p in patterns)

    def extract_function_name(self, line):
        line = re.sub(r"^\d+[.、]\s*", "", line)
        line = re.sub(r"^功能[：:]\s*", "", line)
        line = re.sub(r"^#+\s*", "", line)
        line = re.sub(r"^\[|\]$", "", line)
        return line

    def generate_test_cases(self):
        for func in self.functions:
            self.test_cases.append(
                {
                    "name": f"test_{func['name']}_success",
                    "type": "positive",
                    "description": f"正常{func['name']}",
                    "steps": func["steps"],
                }
            )

            if "输入" in str(func["steps"]):
                self.test_cases.append(
                    {
                        "name": f"test_{func['name']}_empty_input",
                        "type": "negative",
                        "description": f"{func['name']}-空输入",
                        "steps": func["steps"],
                    }
                )

            if "手机" in str(func["steps"]) or "电话" in str(func["steps"]):
                self.test_cases.append(
                    {
                        "name": f"test_{func['name']}_invalid_format",
                        "type": "negative",
                        "description": f"{func['name']}-格式错误",
                        "steps": func["steps"],
                    }
                )

    def generate_script(self):
        script = f'''# -*- encoding=utf-8 -*-
"""
自动生成的测试脚本
生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""

from airtest.core.api import *
from poco.drivers.android.uiautomation import AndroidUiautomationPoco

poco = AndroidUiautomationPoco(use_adb=True)
auto_setup(__file__)


class AutoTest:
    PACKAGE = "com.example.app"

    def setup_class(self):
        start_app(self.PACKAGE)
        sleep(2)

    def teardown_class(self):
        stop_app(self.PACKAGE)
'''
        for i, case in enumerate(self.test_cases, 1):
            script += f"""
    def {case["name"]}(self):
        # {case["description"]}
"""
            for step in case["steps"][:5]:
                script += f"        # {step}\n"

        script += """

if __name__ == "__main__":
    test = AutoTest()
    test.setup_class()
"""
        for case in self.test_cases:
            script += f"    test.{case['name']}()\n"
        script += "    test.teardown_class()\n"

        return script

    def parse_pdf(self, content):
        return {"error": "PDF解析需要额外库支持，建议转换为文本格式"}

    def parse_docx(self, content):
        return {"error": "DOCX解析需要额外库支持，建议转换为文本格式"}


if __name__ == "__main__":
    parser = DocumentParser()

    sample = """
功能：用户登录
1. 用户进入登录页面
2. 输入手机号
3. 输入密码
4. 点击登录按钮
5. 验证登录结果
"""

    result = parser.parse_text(sample)
    print(json.dumps(result, ensure_ascii=False, indent=2))
