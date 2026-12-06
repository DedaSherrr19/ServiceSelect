const problem_select=document.getElementById('problem');
const submit_button=document.getElementById('submit');
const result=document.getElementById('result');
submit_button.addEventListener('click',()=>{
    const service_code=problem_select.value;
    result.textContent=service_code
});