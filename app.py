import streamlit as st
import pandas as pd
import os

# ================= 配置区域 =================
# 请将下面的文件名替换为你生成的最新 Excel 文件名
# 例如: excel_name = "刷题库_完整内容版_10点14分46秒.xlsx"
excel_name = "刷题库.xlsx" 
# ===========================================

st.set_page_config(page_title="2026 专利法刷题系统", layout="wide")

@st.cache_data
def load_data(file_path):
    if not os.path.exists(file_path):
        return None
    return pd.read_excel(file_path)

def main():
    st.title("📚 2026 专利代理师资格考试 - 刷题系统")
    
    # 1. 加载数据
    current_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(current_dir, excel_name)
    
    df = load_data(file_path)
    
    if df is None:
        st.error(f"❌ 找不到文件: {excel_name}，请确保它和 app.py 在同一目录下。")
        return

    # 2. 侧边栏：选择章节
    chapter_list = df['章节'].unique()
    selected_chapter = st.sidebar.selectbox("📂 选择练习章节", chapter_list)
    
    # 筛选当前章节数据
    subset = df[df['章节'] == selected_chapter].reset_index(drop=True)
    
    st.header(f"📝 {selected_chapter} (共 {len(subset)} 题)")
    st.info("💡 说明：请在输入框填写答案（如 A、ABC），做完后点击底部按钮交卷。")

    # 初始化 session_state 用来存用户答案
    if 'user_answers' not in st.session_state:
        st.session_state.user_answers = {}

    # 3. 渲染题目 (使用 Form 表单，防止每填一个刷新一次)
    with st.form(key='exam_form'):
        for index, row in subset.iterrows():
            q_num = row['题号']
            q_text = row['题目(完整)']
            
            st.markdown(f"### 第 {q_num} 题")
            # 显示题目内容 (处理换行显示)
            st.text(q_text) 
            
            # 生成唯一的 key
            input_key = f"{selected_chapter}_{q_num}"
            
            # 输入框
            st.text_input(
                label=f"请输入第 {q_num} 题答案:",
                key=input_key,
                placeholder="例如: A 或 ABC"
            )
            
            st.markdown("---")

        # 提交按钮
        submit_button = st.form_submit_button(label="🚀 提交本章试卷 (交卷)")

    # 4. 交卷后的逻辑
    if submit_button:
        score = 0
        total = len(subset)
        wrong_list = []
        
        st.divider()
        st.subheader("📊 判卷结果")
        
        for index, row in subset.iterrows():
            q_num = row['题号']
            input_key = f"{selected_chapter}_{q_num}"
            
            # 获取用户输入 (去除空格，转大写)
            user_ans = st.session_state.get(input_key, "").strip().upper()
            
            # 获取正确答案 (清洗数据，只要 A-D)
            # Excel 里的 '答案(仅选项)' 可能包含 "1.ABD" 这种脏数据，需要提取纯字母
            raw_correct_ans = str(row['答案(仅选项)']).strip().upper()
            
            # 简单清洗：只保留 A,B,C,D
            correct_ans = "".join([c for c in raw_correct_ans if c in 'ABCD'])
            
            # 判分逻辑
            is_correct = (user_ans == correct_ans)
            if is_correct:
                score += 1
            else:
                wrong_list.append({
                    "num": q_num,
                    "user": user_ans,
                    "correct": correct_ans,
                    "explain": row['答案(完整解析)']
                })

        # 显示分数
        final_score = int((score / total) * 100)
        if final_score >= 80:
            st.balloons()
            st.success(f"🎉 成绩：{final_score} 分 ({score}/{total}) - 太棒了！")
        else:
            st.warning(f"成绩：{final_score} 分 ({score}/{total}) - 继续加油！")

        # 5. 显示错题解析
        if wrong_list:
            st.subheader("❌ 错题回顾 & 解析")
            for item in wrong_list:
                with st.expander(f"第 {item['num']} 题 (你选: {item['user']} | 正确: {item['correct']})", expanded=True):
                    st.error(f"你的答案: {item['user']} ❌")
                    st.success(f"正确答案: {item['correct']}")
                    st.markdown("**【详细解析】**")
                    st.write(item['explain'])
        else:
            st.success("全对！你也太强了吧！👏")

if __name__ == "__main__":
    main()