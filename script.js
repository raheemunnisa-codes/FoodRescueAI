const list = document.getElementById('foodList');
const form = document.getElementById('foodForm');
const message = document.getElementById('formMessage');
async function loadFood(){
  try {
    const response = await fetch('/api/food');
    if(!response.ok) throw Error('Could not load food');
    const items = await response.json();
    list.replaceChildren();
    if(!items.length){list.textContent='No food listed yet. Be the first to donate!';return;}
    for(const item of items){
      const card=document.createElement('article');card.className='food-card';
      const title=document.createElement('h3');title.textContent=item.name;
      const qty=document.createElement('p');qty.textContent='Quantity: '+item.quantity;
      const location=document.createElement('p');location.textContent='Pickup: '+item.location;
      const status=document.createElement('div');status.className='tag';status.textContent=item.status;
      const button=document.createElement('button');button.className='btn';button.textContent='Request Food';button.disabled=item.status!=='Available';
      button.addEventListener('click',async()=>{
    const requestForm = document.getElementById('requestForm');
    requestForm.dataset.foodId = item.id;
    requestForm.style.display = 'block';
    requestForm.scrollIntoView();
    return; 
        try{const res=await fetch('/api/food/'+item.id+'/request',{method:'POST'});const data=await res.json();if(!res.ok)throw Error(data.error);alert(data.message);loadFood();}catch(err){alert(err.message);}
      });
      card.append(title,qty,location,status,button);list.append(card);
    }
  }catch(err){list.textContent=err.message;}
}
form.addEventListener('submit',async(event)=>{
  event.preventDefault();message.textContent='Saving...';
  const data=Object.fromEntries(new FormData(form).entries());
  try{const res=await fetch('/api/food',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});const result=await res.json();if(!res.ok)throw Error(result.error);form.reset();message.textContent='Food posted successfully!';loadFood();}catch(err){message.textContent=err.message;}
});
loadFood();
document.getElementById('requestForm').addEventListener('submit', async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
const data = Object.fromEntries(new FormData(form).entries());
const foodId = form.dataset.foodId;
const response = await fetch('/api/food/' + foodId + '/request', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(data)
});
    const result = await response.json();
    alert(result.message || result.error);
});