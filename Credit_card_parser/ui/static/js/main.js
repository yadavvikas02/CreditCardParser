function showToast(message,duration=3000,type='success'){
  const t=document.getElementById('toast');
  t.textContent=message;
  t.style.backgroundColor=(type==='error')?'#ef4444':'#22c55e';
  t.classList.add('show');
  setTimeout(()=>t.classList.remove('show'),duration);
}
window.addEventListener('DOMContentLoaded',()=>{
  document.querySelectorAll('.message').forEach(m=>{
    const text=m.textContent.trim();
    if(text) showToast(text,4000,m.classList.contains('error')?'error':'success');
  });
});
