---
name: airtest-auto-generator
version: 2.0.0
description: AirTest 自动化测试脚本生成器 - 支持需求文档/截图/步骤转换为完整测试脚本
author: Sisyphus
trigger:
  - airtest 脚本生成
  - 自动化测试脚本
  - app测试脚本
  - 手机自动化
  - 需求转脚本
  - 截图转脚本
  - 手工转自动化
capabilities:
  - 需求文档解析生成脚本
  - 截图识别元素生成脚本
  - 测试步骤转换为脚本
  - 完整测试脚本框架生成
  - 测试报告自动生成
category: testing
---

# AirTest 自动化测试脚本生成器 v2.0

## 概述

本 Skill 支持多种输入方式生成完整的 AirTest 自动化测试脚本：
- 需求文档 → 测试脚本
- APP截图 → 元素识别脚本
- 测试步骤 → 可执行脚本

## 触发词

airtest 脚本生成、自动化测试脚本、app测试脚本、手机自动化、需求转脚本、截图转脚本、手工转自动化

## 输入方式

### 方式1：需求文档生成脚本

支持格式：Word、PDF、Markdown、TXT

输入示例（登录功能需求）：
```
功能：用户登录
1. 用户进入登录页面
2. 输入手机号（11位数字）
3. 输入密码（6-20位）
4. 点击登录按钮
5. 系统验证账号密码
6. 验证成功进入首页，失败提示错误
```

生成的脚本：
```python
# -*- encoding=utf-8 -*-
from airtest.core.api import *
from poco.drivers.android.uiautomation import AndroidUiautomationPoco

poco = AndroidUiautomationPoco(use_adb=True)
auto_setup(__file__)

class LoginTest:
    """登录功能测试"""
    
    PACKAGE = "com.example.app"
    
    def setup_class(self):
        """测试类初始化"""
        start_app(self.PACKAGE)
        sleep(2)
    
    def test_login_success(self):
        """测试正常登录"""
        # 1. 输入手机号
        poco("com.example.app:id/phone").set_text("13800138000")
        sleep(0.5)
        
        # 2. 输入密码
        poco("com.example.app:id/password").set_text("123456")
        sleep(0.5)
        
        # 3. 点击登录
        poco("com.example.app:id/login_btn").click()
        sleep(2)
        
        # 4. 验证进入首页
        assert poco("com.example.app:id/home").exists(), "未进入首页"
    
    def test_login_empty_phone(self):
        """测试手机号为空"""
        poco("com.example.app:id/password").set_text("123456")
        poco("com.example.app:id/login_btn").click()
        sleep(1)
        assert poco("com.example.app:id/error_tip").exists(), "未提示错误"
    
    def test_login_invalid_phone(self):
        """测试手机号格式错误"""
        poco("com.example.app:id/phone").set_text("123")
        poco("com.example.app:id/login_btn").click()
        sleep(1)
        assert poco("com.example.app:id/error_tip").exists(), "未提示格式错误"
    
    def test_login_wrong_password(self):
        """测试密码错误"""
        poco("com.example.app:id/phone").set_text("13800138000")
        poco("com.example.app:id/password").set_text("wrong")
        poco("com.example.app:id/login_btn").click()
        sleep(1)
        assert poco("com.example.app:id/error_tip").exists(), "未提示密码错误"
    
    def teardown_class(self):
        """测试类清理"""
        stop_app(self.PACKAGE)


if __name__ == "__main__":
    test = LoginTest()
    test.setup_class()
    test.test_login_success()
    test.teardown_class()
```

### 方式2：截图识别生成脚本

输入：APP 界面截图

处理流程：
1. 图像识别提取 UI 元素
2. 生成元素定位代码
3. 填充测试逻辑

生成的脚本结构：
```python
# -*- encoding=utf-8 -*-
from airtest.core.api import *
from poco.drivers.android.uiautomation import AndroidUiautomationPoco

poco = AndroidUiautomationPoco(use_adb=True)
auto_setup(__file__)

class ScreenTest:
    """截图识别测试"""
    
    # 元素映射表（基于截图分析生成）
    ELEMENTS = {
        "用户名输入框": "com.example.app:id/username",
        "密码输入框": "com.example.app:id/password",
        "登录按钮": "com.example.app:id/login_btn",
        "注册按钮": "com.example.app:id/register_btn",
        "忘记密码": "com.example.app:id/forgot_password",
    }
    
    def input_username(self, text):
        """输入用户名"""
        poco(self.ELEMENTS["用户名输入框"]).set_text(text)
    
    def input_password(self, text):
        """输入密码"""
        poco(self.ELEMENTS["密码输入框"]).set_text(text)
    
    def click_login(self):
        """点击登录"""
        poco(self.ELEMENTS["登录按钮"]).click()
    
    def login(self, username, password):
        """完整登录流程"""
        self.input_username(username)
        self.input_password(password)
        self.click_login()
        sleep(2)
```

### 方式3：测试步骤转换为脚本

输入示例：
```
1. 启动APP
2. 点击"我的"Tab
3. 点击"设置"
4. 点击"退出登录"
5. 确认退出
```

生成的脚本：
```python
# -*- encoding=utf-8 -*-
from airtest.core.api import *

auto_setup(__file__)

def test_logout_flow():
    """测试退出登录流程"""
    
    # 1. 启动APP
    start_app("com.example.app")
    sleep(2)
    
    # 2. 点击"我的"Tab
    poco("com.example.app:id/tab_my").click()
    sleep(1)
    
    # 3. 点击"设置"
    poco("com.example.app:id/settings").click()
    sleep(1)
    
    # 4. 点击"退出登录"
    poco("com.example.app:id/logout").click()
    sleep(0.5)
    
    # 5. 确认退出
    poco("com.example.app:id/confirm").click()
    sleep(1)
    
    # 验证
    assert poco("com.example.app:id/login_page").exists(), "未回到登录页"


if __name__ == "__main__":
    test_logout_flow()
```

## 完整测试脚本模板

```python
# -*- encoding=utf-8 -*-
"""
{项目名称}自动化测试脚本
生成时间: {timestamp}
"""

from airtest.core.api import *
from poco.drivers.android.uiautomation import AndroidUiautomationPoco
from airtest.report.report import LogToHtml
import os


class BaseTestCase:
    """测试基类"""
    
    PACKAGE = "{包名}"
    DEVICE = "Android"
    
    def setup_method(self):
        """每个测试方法前执行"""
        start_app(self.PACKAGE)
        sleep(2)
    
    def teardown_method(self):
        """每个测试方法后执行"""
        stop_app(self.PACKAGE)
    
    def capture(self, name=""):
        """截图"""
        filename = f"report/{name or 'screenshot'}_{int(time.time())}.png"
        snapshot(filename=filename)
        return filename
    
    def wait_element(self, element, timeout=10):
        """等待元素"""
        return poco(element).wait(timeout=timeout)


class {模块名}Test(BaseTestCase):
    """{模块名}测试"""
    
    def test_{用例名}(self):
        """{用例描述}"""
        # 测试步骤
        pass
    
    # --- 正向用例 ---
    def test_{正向用例1}(self):
        """{正向用例1描述}"""
        pass
    
    # --- 异常用例 ---
    def test_{异常用例1}(self):
        """{异常用例1描述}"""
        pass
    
    # --- 边界用例 ---
    def test_{边界用例1}(self):
        """{边界用例1描述}"""
        pass


def run_tests():
    """批量运行测试"""
    test_cases = [
        {模块名}Test("test_{用例1}"),
        {模块名}Test("test_{用例2}"),
    ]
    
    results = []
    for case in test_cases:
        try:
            case.setup_method()
            case.run()
            results.append({"case": case, "status": "PASS"})
        except Exception as e:
            results.append({"case": case, "status": "FAIL", "error": str(e)})
        finally:
            case.teardown_method()
    
    return results


def generate_report():
    """生成测试报告"""
    log = LogToHtml(
        script_root=os.path.dirname(__file__),
        log_file="air/log.txt",
        output_dir="report"
    )
    log.report()


if __name__ == "__main__":
    run_tests()
    generate_report()
```

## 测试用例设计

自动生成以下类型用例：

| 类型 | 比例 | 示例 |
|------|------|------|
| 正向用例 | 60% | 正常登录、正常支付 |
| 异常用例 | 25% | 空输入、格式错误、密码错误 |
| 边界用例 | 15% | 最大长度、最小值、临界值 |

## 元素定位策略

优先使用以下定位方式：
1. **resource-id** - 唯一标识（推荐）
2. **text** - 文本内容
3. **bounds** - 坐标区域
4. **image** - 图像识别（最后选择）

## 使用示例

### 示例1：解析需求文档

用户提供需求文档（登录功能），自动生成：
- 测试脚本
- 测试用例设计
- 元素定位建议

### 示例2：上传界面截图

用户提供 APP 登录界面截图，自动：
- 识别可交互元素
- 生成元素映射表
- 生成基础脚本框架

### 示例3：提供测试步骤

用户提供：
```
1. 打开APP
2. 点击分类
3. 选择商品
4. 加入购物车
5. 点击结算
```

自动生成完整可执行脚本

## 工具文件

- `templates/script_template.py` - 脚本模板
- `tools/document_parser.py` - 文档解析工具
- `tools/screenshot_analyzer.py` - 截图分析工具
- `tools/step_converter.py` - 步骤转换工具
- `tools/test_runner.py` - 测试执行工具

## 版本

v2.0.0 - 支持需求文档/截图/步骤三种输入方式生成完整测试脚本