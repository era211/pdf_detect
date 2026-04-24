#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试修复效果的脚本
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_sentence_splitting():
    print("=" * 60)
    print("测试1: 句子拆分功能")
    print("=" * 60)
    
    from backend.diff_engine import DiffEngine
    
    engine = DiffEngine()
    
    test_cases = [
        "你好，世界！这是一个测试句子。第二个句子。",
        "Hello world! This is a test. Second sentence.",
        "中文句子。English sentence. 混合测试。",
        "这是第一句。引号后面的句子：\"他说。\"然后继续。",
    ]
    
    for i, text in enumerate(test_cases, 1):
        print(f"\n测试用例 {i}: {repr(text)}")
        sentences = engine._split_sentences_improved(text)
        print(f"拆分结果 ({len(sentences)} 个句子):")
        for j, sent in enumerate(sentences, 1):
            print(f"  {j}. {repr(sent)}")
    
    return True

def test_sentence_matching():
    print("\n" + "=" * 60)
    print("测试2: 句子级比对（相似度匹配）")
    print("=" * 60)
    
    from backend.diff_engine import DiffEngine
    
    engine = DiffEngine()
    
    old_text = """
    这是第一个句子。
    这是第二个句子。
    这是第三个句子。
    这是第四个句子。
    """
    
    new_text = """
    这是第一个句子。
    这是修改后的第二个句子。
    这是新增的句子。
    这是第三个句子。
    """
    
    print("\n原始文本:")
    print(old_text.strip())
    print("\n修改后文本:")
    print(new_text.strip())
    
    result = engine.compare_sentences(old_text, new_text)
    
    print(f"\n比对结果 ({len(result)} 个分段):")
    for i, item in enumerate(result, 1):
        seg_type = item['type']
        print(f"\n  {i}. 类型: {seg_type}")
        
        if seg_type == 'unchanged':
            print(f"     内容: {item.get('content', '')[:50]}...")
        elif seg_type == 'added':
            print(f"     新增内容: {item.get('content', '')}")
        elif seg_type == 'deleted':
            print(f"     删除内容: {item.get('content', '')}")
        elif seg_type == 'modified':
            old_content = item.get('old_content', '')
            new_content = item.get('new_content', '')
            print(f"     修改前: {old_content}")
            print(f"     修改后: {new_content}")
            inline_diff = item.get('inline_diff', {})
            if inline_diff:
                print(f"     行内差异: {inline_diff}")
    
    stats = engine.get_statistics(result)
    print(f"\n统计信息: {stats}")
    
    return True

def test_similarity_calculation():
    print("\n" + "=" * 60)
    print("测试3: 相似度计算")
    print("=" * 60)
    
    from backend.diff_engine import DiffEngine
    
    engine = DiffEngine()
    
    test_pairs = [
        ("这是一个测试句子", "这是一个测试句子"),
        ("这是一个测试句子", "这是修改后的测试句子"),
        ("完全不同的句子", "另一个完全不同的句子"),
        ("Hello world", "Hello world"),
        ("Hello world", "Hello new world"),
    ]
    
    for text1, text2 in test_pairs:
        similarity = engine._calculate_similarity(text1, text2)
        print(f"\n  文本1: {repr(text1)}")
        print(f"  文本2: {repr(text2)}")
        print(f"  相似度: {similarity:.4f}")
    
    return True

def test_chinese_font_registration():
    print("\n" + "=" * 60)
    print("测试4: 中文字体注册")
    print("=" * 60)
    
    try:
        from backend.report_generator import ReportGenerator
        
        reports_folder = os.path.join(os.path.dirname(__file__), 'reports')
        if not os.path.exists(reports_folder):
            os.makedirs(reports_folder)
        
        generator = ReportGenerator(reports_folder)
        
        print(f"\n  使用字体: {generator.font_name}")
        print(f"  粗体字体: {generator.font_name_bold}")
        
        print("\n  测试生成报告...")
        
        diff_result = [
            {
                'type': 'unchanged',
                'content': '这是一个未变化的测试段落。',
                'old_index': 0,
                'new_index': 0
            },
            {
                'type': 'modified',
                'old_content': '这是修改前的内容。',
                'new_content': '这是修改后的内容。',
                'old_index': 1,
                'new_index': 1
            },
            {
                'type': 'added',
                'content': '这是新增的段落。',
                'old_index': None,
                'new_index': 2
            },
            {
                'type': 'deleted',
                'content': '这是删除的段落。',
                'old_index': 2,
                'new_index': None
            }
        ]
        
        stats = {
            'total_segments': 4,
            'unchanged': 1,
            'added': 1,
            'deleted': 1,
            'modified': 1,
            'added_words': 10,
            'deleted_words': 10,
            'changed_words': 20,
            'change_ratio': 0.75
        }
        
        report_path = generator.generate_report(
            '原始文件.pdf',
            '修改文件.pdf',
            diff_result,
            stats
        )
        
        if report_path:
            print(f"  ✓ 报告生成成功: {report_path}")
        else:
            print("  ✗ 报告生成失败")
        
        return True
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"  ✗ 测试失败: {e}")
        return False

def test_chinese_detection():
    print("\n" + "=" * 60)
    print("测试5: 中文字符检测")
    print("=" * 60)
    
    from backend.diff_engine import DiffEngine
    
    engine = DiffEngine()
    
    test_cases = [
        "这是中文",
        "This is English",
        "混合中文English",
        "12345",
        "",
    ]
    
    for text in test_cases:
        has_chinese = engine._contains_chinese(text)
        print(f"\n  文本: {repr(text)}")
        print(f"  包含中文: {has_chinese}")
    
    return True

def main():
    print("\n" + "#" * 60)
    print("#              PDF 差异对比修复效果测试")
    print("#" * 60)
    
    tests = [
        ("句子拆分功能", test_sentence_splitting),
        ("句子级比对（相似度匹配）", test_sentence_matching),
        ("相似度计算", test_similarity_calculation),
        ("中文字体注册", test_chinese_font_registration),
        ("中文字符检测", test_chinese_detection),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            import traceback
            traceback.print_exc()
            results.append((name, False))
    
    print("\n" + "#" * 60)
    print("#                    测试结果汇总")
    print("#" * 60)
    
    for name, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"  {name}: {status}")
    
    print("\n" + "#" * 60)
    print("#                    测试完成")
    print("#" * 60)

if __name__ == '__main__':
    main()
