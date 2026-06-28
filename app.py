import truststore
truststore.inject_into_ssl()

import streamlit as st
from google import genai
import anthropic

st.set_page_config(page_title="津軽弁変換アプリ", page_icon="🍎")

with st.sidebar:
    st.header("設定")
    gemini_api_key = st.text_input("Gemini API キー", type="password", placeholder="Gemini API キーを入力...")
    anthropic_api_key = st.text_input("Anthropic API キー", type="password", placeholder="Anthropic API キーを入力...")
    st.markdown("---")
    st.markdown("**使い方**")
    st.markdown("1. いずれかの API キーを入力")
    st.markdown("2. 変換したいテキストを入力")
    st.markdown("3. 「変換する」ボタンを押す")

st.title("🍎 津軽弁変換アプリ")
st.caption("入力したテキストをきつめの青森弁（津軽弁）に変換します")

input_text = st.text_area("変換したいテキストを入力してください", height=150, placeholder="例：今日はいい天気ですね。どこかに出かけますか？")

PROMPT_TEMPLATE = """あなたは青森県津軽地方の方言（津軽弁）の専門家です。
以下のテキストを、ネイティブの津軽弁話者が話すような、きつめの本格的な津軽弁に変換してください。

津軽弁の特徴：
- 語尾に「〜だべ」「〜だじゃ」「〜けず」「〜わい」「〜ねが」などを使う
- 「〜している」→「〜してる」→「〜してらず」のように変化する
- 「わたし」→「わ」、「あなた」→「なん」
- 「〜ません」→「〜ねぇ」
- 「とても」→「めっけ」「したっけ」
- 「おはようございます」→「おはよごす」
- 「〜ですか」→「〜だが？」「〜だべが？」
- イントネーションや省略が多い本物の津軽弁を使う
- できるだけ難解で濃い津軽弁にする

変換するテキスト：
{input_text}

津軽弁への変換結果のみを出力してください（説明は不要）："""

if st.button("変換する", type="primary", use_container_width=True):
    if not gemini_api_key and not anthropic_api_key:
        st.error("サイドバーに Gemini API キーまたは Anthropic API キーを入力してください。")
    elif not input_text.strip():
        st.warning("テキストを入力してください。")
    else:
        with st.spinner("津軽弁に変換中..."):
            try:
                prompt = PROMPT_TEMPLATE.format(input_text=input_text)

                if gemini_api_key:
                    client = genai.Client(api_key=gemini_api_key)
                    response = client.models.generate_content(
                        model="gemini-2.0-flash",
                        contents=prompt,
                    )
                    result = response.text
                else:
                    client = anthropic.Anthropic(api_key=anthropic_api_key)
                    response = client.messages.create(
                        model="claude-opus-4-7",
                        max_tokens=1024,
                        messages=[{"role": "user", "content": prompt}],
                    )
                    result = response.content[0].text

                st.markdown("### 変換結果")
                st.success(result)

            except Exception as e:
                error_msg = str(e)
                if "API_KEY_INVALID" in error_msg or "invalid" in error_msg.lower():
                    st.error("APIキーが無効です。正しいAPIキーを入力してください。")
                elif "timeout" in error_msg.lower() or "deadline" in error_msg.lower():
                    st.error("タイムアウトしました。時間をおいて再試行してください。")
                elif "quota" in error_msg.lower():
                    st.error("APIの利用制限に達しました。しばらくしてから再試行してください。")
                else:
                    st.error(f"エラーが発生しました: {error_msg}")
