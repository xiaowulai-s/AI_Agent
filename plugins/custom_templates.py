"""自定义模板插件 - 示例插件。

提供自定义项目模板。
"""

from __future__ import annotations

import logging

from ias.plugin.plugin_manager import IASPlugin

logger = logging.getLogger(__name__)

# 插件信息
PLUGIN_INFO = {
    "name": "自定义模板插件",
    "version": "1.0.0",
    "description": "提供额外的项目模板",
    "author": "IAS Team",
    "dependencies": [],
}


class CustomTemplatePlugin(IASPlugin):
    """自定义模板插件。"""

    def on_load(self) -> None:
        """插件加载。"""
        logger.info("自定义模板插件已加载")

    def get_templates(self) -> list[dict[str, Any]]:
        """获取自定义模板。"""
        return [
            {
                "id": "fastapi_basic",
                "name": "FastAPI 基础项目",
                "description": "创建 FastAPI Web 应用",
                "language": "python",
                "framework": "fastapi",
            },
            {
                "id": "flask_basic",
                "name": "Flask 基础项目",
                "description": "创建 Flask Web 应用",
                "language": "python",
                "framework": "flask",
            },
            {
                "id": "react_component",
                "name": "React 组件",
                "description": "创建 React 组件",
                "language": "javascript",
                "framework": "react",
            },
        ]

    def get_template_content(self, template_id: str) -> str | None:
        """获取模板内容。

        Args:
            template_id: 模板ID

        Returns:
            模板内容或 None
        """
        templates = {
            "fastapi_basic": self._fastapi_template(),
            "flask_basic": self._flask_template(),
            "react_component": self._react_template(),
        }

        return templates.get(template_id)

    def _fastapi_template(self) -> str:
        """FastAPI 模板。"""
        return '''
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Item(BaseModel):
    name: str
    price: float

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.post("/items/")
def create_item(item: Item):
    return item
'''

    def _flask_template(self) -> str:
        """Flask 模板。"""
        return '''
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/')
def hello():
    return jsonify({"message": "Hello, World!"})

if __name__ == '__main__':
    app.run(debug=True)
'''

    def _react_template(self) -> str:
        """React 组件模板。"""
        return '''
import React from 'react';

interface Props {
    title: string;
}

export const MyComponent: React.FC<Props> = ({ title }) => {
    return (
        <div>
            <h1>{title}</h1>
        </div>
    );
};
'''
