const problem_select=document.getElementById('problem');
const submit_button=document.getElementById('submit');
const result=document.getElementById('result');
const map_image=document.getElementById('map');
const map_marker=document.getElementById('map-marker');
const map_position=document.getElementById('map-position');
const map_viewport=document.getElementById('map-viewport');
const map_area=document.getElementById('map-area');
const zoom_in=document.getElementById('zoom-in');
const zoom_out=document.getElementById('zoom-out');
const [map_left, map_top, map_width, map_height]=
    map_image.dataset.viewBox.split(' ').map(Number);
const max_zoom=16;
const zoom_step=1.5;
let selected_point=null;
let zoom_level=1;
const workshop_markers=new Map();

submit_button.addEventListener('click',async ()=>{
    if (selected_point===null) {
        result.textContent='Сначала выбери точку на карте.';
        return;
    }
    const request_data={
        x:selected_point.x,
        y:selected_point.y,
        service:Number(problem_select.value),
    };
    submit_button.disabled=true;
    result.textContent='Подбираем автосервис…';
    try {
        const response=await fetch('/requests',{
            method:'POST',
            headers:{'Content-Type':'application/json'},
            body:JSON.stringify(request_data),
        });
        if (response.ok) {
            const data=await response.json();
            result.textContent=data.message;
            await workshops_ready;
            highlightWorkshop(data.provider_id,data.has_free_places);
        } else if (response.headers.get('content-type')?.startsWith('text/plain')) {
            result.textContent=await response.text();
        } else {
            result.textContent='Ошибка сервера: '+response.status;
        }
    } catch {
        result.textContent='Не удалось связаться с сервером.';
    } finally {
        submit_button.disabled=false;
    }
});

map_image.addEventListener('click',(event)=>{
    const map_rect=map_image.getBoundingClientRect();
    const fraction_x=(event.clientX-map_rect.left)/map_rect.width;
    const fraction_y=(event.clientY-map_rect.top)/map_rect.height;

    selected_point={x:map_left+fraction_x*map_width, y:map_top+fraction_y*map_height,};

    map_marker.style.left=fraction_x*100+'%';
    map_marker.style.top=fraction_y*100+'%';
    map_marker.hidden=false;
    map_position.textContent='X = '+selected_point.x.toFixed(2)
        +', Y = '+selected_point.y.toFixed(2);
});


function changeZoom(next_zoom) {
    const center_x=(map_viewport.scrollLeft+map_viewport.clientWidth/2)/map_area.clientWidth;
    const center_y=(map_viewport.scrollTop+map_viewport.clientHeight/2)/map_area.clientHeight;

    zoom_level=Math.max(1, Math.min(max_zoom, next_zoom));
    map_area.style.width=zoom_level*100+'%';
    map_viewport.scrollLeft=center_x*map_area.clientWidth-map_viewport.clientWidth/2;
    map_viewport.scrollTop=center_y*map_area.clientHeight-map_viewport.clientHeight/2;

    zoom_in.disabled=zoom_level===max_zoom;
    zoom_out.disabled=zoom_level===1;
}
zoom_in.addEventListener('click',()=>changeZoom(zoom_level*zoom_step));
zoom_out.addEventListener('click',()=>changeZoom(zoom_level/zoom_step));

async function loadWorkshops() {
    const response=await fetch('/workshops');
    if (!response.ok) throw new Error('Не удалось загрузить автосервисы.');
    const workshops=await response.json();

    for (const workshop of workshops) {
        const marker=document.createElement('span');
        marker.className='workshop-marker';
        marker.setAttribute('aria-hidden','true');
        marker.style.left=(workshop.x-map_left)/map_width*100+'%';
        marker.style.top=(workshop.y-map_top)/map_height*100+'%';
        map_area.append(marker);
        workshop_markers.set(workshop.id,marker);
    }
}

function highlightWorkshop(provider_id,has_free_places) {
    for (const marker of workshop_markers.values()) {
        marker.classList.remove('workshop-free','workshop-full');
    }

    const marker=workshop_markers.get(provider_id);
    if (marker) {
        marker.classList.add(has_free_places?'workshop-free':'workshop-full');
    }
}

const workshops_ready=loadWorkshops().catch(()=>{
    if (result.textContent==='') {
        result.textContent='Не удалось загрузить автосервисы.';
    }
});
