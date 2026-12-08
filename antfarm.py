name: 蚂蚁庄园答案推送
on:
  workflow_dispatch:
  schedule:
    - cron: '0 17 * * *'
    - cron: '0 19 * * *'
    - cron: '0 21 * * *'
    - cron: '0 23 * * *'
jobs:
  run-task:
    runs-on: ubuntu-latest
    env:
      TZ: Asia/Shanghai
    steps:
      - name: 检出仓库代码
        uses: actions/checkout@v4
        with:
          persist-credentials: true

      - name: 获取北京时间今日日期
        id: gettoday
        run: echo "today=$(date +%Y-%m-%d)" >> $GITHUB_OUTPUT

      - name: shell层预判断是否已推送
        id: checkflag
        run: |
          if [ -f flag.txt ]; then
            content=$(cat flag.txt)
            if [ "$content" = "${{ steps.gettoday.outputs.today }}" ]; then
              echo "skip=true" >> $GITHUB_OUTPUT
              echo "✅shell判断今日已推送，跳过全部任务"
            else
              echo "skip=false" >> $GITHUB_OUTPUT
            fi
          else
            echo "skip=false" >> $GITHUB_OUTPUT
          fi

      - name: Setup Python
        if: steps.checkflag.outputs.skip == 'false'
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install dependencies
        if: steps.checkflag.outputs.skip == 'false'
        run: pip install requests beautifulsoup4

      - name: 执行抓取推送脚本
        if: steps.checkflag.outputs.skip == 'false'
        env:
          WECOM_WEBHOOK_KEY: ${{ secrets.WECOM_WEBHOOK_KEY }}
        run: python antfarm.py

      - name: git回写flag.txt到仓库
        if: steps.checkflag.outputs.skip == 'false'
        run: |
          git config --global user.name "github-actions[bot]"
          git config --global user.email "github-actions[bot]@users.noreply.github.com"
          git add flag.txt
          if git diff --cached --quiet; then
            echo "ℹ️ flag.txt无变更，跳过提交"
          else
            git commit -m "auto mark pushed ${{ steps.gettoday.outputs.today }}"
            git push || { echo "⚠️git push失败，flag未回写仓库，下一轮会再次执行"; exit 0; }
          fi
