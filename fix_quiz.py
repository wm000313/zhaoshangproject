import re

with open('chat.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the corrupted answerQ function and replace it
# The corrupted function starts with "function answerQ(idx){" and has expense/income/goal code
# We need to find where it ends and replace with correct code

# Find the answerQ function start
pattern = r'function answerQ\(idx\)\{[^}]+\?'
# Actually let's use a simpler approach - find the function and replace it

# The correct answerQ and nextQ functions
new_functions = '''function answerQ(idx){
  if(state.quizAnswered) return;
  state.quizAnswered=true;
  const q=QUESTIONS[state.quizIndex];
  const correct=idx===q.ans;
  const opts=document.querySelectorAll('.quiz-opt');
  opts.forEach((opt,i)=>{
    opt.disabled=true;
    if(i===q.ans) opt.classList.add('correct');
    else if(i===idx&&!correct) opt.classList.add('wrong');
  });
  if(correct) state.quizScore+=10;
  const fb=document.getElementById('quiz-feedback');
  fb.className=`quiz-feedback show ${correct?'correct':'wrong'}`;
  fb.textContent=correct?'🎉 回答正确！'+q.explain:'❌ 回答错误！'+q.explain;
  document.querySelector('.quiz-score').textContent=`🏆 ${state.quizScore}分`;
  document.getElementById('quiz-next-btn').className='quiz-next show';
}

function nextQ(){
  state.quizIndex++;
  if(state.quizIndex>=QUESTIONS.length){
    const total=QUESTIONS.length;
    const correct=state.quizScore/10;
    let emoji='💪',title='继续加油！';
    if(state.quizScore>=90){emoji='🏆';title='理财达人！'}
    else if(state.quizScore>=70){emoji='🌟';title='理财能手！'}
    else if(state.quizScore>=50){emoji='📈';title='理财学徒'}
    const area=document.getElementById('chat-area');
    const wrap=document.createElement('div');
    wrap.className='msg-wrap bot';
    wrap.innerHTML=`<div class="msg-avatar">${emoji}</div><div class="msg-bubble"><div class="msg-content">测验结束！${title}你答对了${correct}/${total}题，共获得${state.quizScore}分！</div></div>`;
    area.appendChild(wrap);
    scrollBottom();
    state.quizPending=false;
  } else {
    showQuiz();
  }
}'''

# Find the start of answerQ function
start_marker = 'function answerQ(idx){'
start_idx = content.find(start_marker)
if start_idx == -1:
    print("Could not find answerQ function")
    exit(1)

# Find the end - look for the next function definition after answerQ
# The function ends before the next function that starts with "function "
# But we need to be careful because answerQ contains nested braces

# Look for the pattern: next function starts after answerQ's closing brace
# We need to find where answerQ ends - it's at the closing brace followed by newline and another function
search_from = start_idx + len(start_marker)

# Find the next "function " after answerQ starts
next_func_idx = content.find('\nfunction ', search_from)
if next_func_idx == -1:
    print("Could not find next function")
    exit(1)

# The end of answerQ is at the closing brace before the next function
# We need to find the matching closing brace
# For simplicity, let's find where the corrupted code ends
# It seems the corruption goes on for quite a while...

# Let's just cut from start_idx to next_func_idx and replace with new functions
content = content[:start_idx] + new_functions + content[next_func_idx:]

with open('chat.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed successfully")
