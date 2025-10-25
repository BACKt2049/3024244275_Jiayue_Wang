import os
import math
import fitz  # PyMuPDF


def split_pdf_by_size(input_pdf_path, output_dir, max_size_mb=50):
    """按文件大小拆分PDF的核心函数 - 使用PyMuPDF"""
    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)
    print(f"📂 输出目录: {output_dir}")

    try:
        # 打开PDF文件
        doc = fitz.open(input_pdf_path)
        total_pages = len(doc)
        print(f"✅ 成功加载PDF，共 {total_pages} 页")

        # 获取文件大小信息
        file_size = os.path.getsize(input_pdf_path)
        print(f"📊 原始文件大小: {file_size / 1024 / 1024:.2f} MB")

        # 计算每页平均大小
        avg_page_size = file_size / total_pages
        print(f"📄 每页平均大小: {avg_page_size / 1024:.2f} KB")

        # 计算拆分方案
        max_size_bytes = max_size_mb * 1024 * 1024
        max_pages_per_file = math.floor(max_size_bytes / avg_page_size)
        total_files = math.ceil(total_pages / max_pages_per_file)
        print(f"🔍 计算完成：将拆分为 {total_files} 个文件，每个最多 {max_pages_per_file} 页")

        # 执行拆分
        for file_num in range(total_files):
            start_page = file_num * max_pages_per_file
            end_page = min((file_num + 1) * max_pages_per_file, total_pages)

            # 创建新文档
            new_doc = fitz.open()

            # 添加页面到新文档
            for page_num in range(start_page, end_page):
                try:
                    new_doc.insert_pdf(doc, from_page=page_num, to_page=page_num)
                except Exception as e:
                    print(f"⚠️ 跳过第 {page_num + 1} 页，因为: {str(e)}")
                    continue

            # 生成输出文件名
            input_filename = os.path.basename(input_pdf_path)
            filename_without_ext = os.path.splitext(input_filename)[0]
            output_filename = f"{filename_without_ext}_part_{file_num + 1}.pdf"
            output_path = os.path.join(output_dir, output_filename)

            # 保存新文档
            new_doc.save(output_path)
            new_doc.close()

            print(f"✅ 已生成 {file_num + 1}/{total_files}：包含第{start_page + 1}-{end_page}页")

        doc.close()
        print(f"\n🎉 所有文件已保存到: {output_dir}")
        return True

    except Exception as e:
        print(f"❌ 拆分失败: {str(e)}")
        return False


def main():
    # --------------------------
    # 👇 在这里修改你的参数
    # --------------------------
    input_pdf_path = r"./gailv_part_5.pdf"  # 你的PDF文件路径
    output_dir = r"./output"  # 输出目录
    max_size_mb = 4  # 每个文件最大大小(MB)

    # 检查输入文件是否存在
    if not os.path.exists(input_pdf_path):
        print(f"❌ 错误: 找不到文件 - {input_pdf_path}")
        return

    # 调用拆分函数
    split_pdf_by_size(input_pdf_path, output_dir, max_size_mb)


if __name__ == "__main__":
    main()