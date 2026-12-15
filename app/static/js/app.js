const $=id=>document.getElementById(id);
const state={lessons:[],subjects:[],teachers:[],editId:null};
const iso=d=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
const today=()=>iso(new Date());
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const tm=v=>String(v||'').slice(0,5);
function toast(msg){$('toast').textContent=msg;$('toast').classList.add('show');clearTimeout(toast.t);toast.t=setTimeout(()=>$('toast').classList.remove('show'),2600)}
async function api(url,opts={}){const r=await fetch(url,{...opts,headers:{...(opts.body?{'Content-Type':'application/json'}:{}),...(opts.headers||{})}});let j={};try{j=await r.json()}catch(e){}if(!r.ok)throw Error(j.error||`Ошибка ${r.status}`);return j}
const list=j=>Array.isArray(j)?j:(j.data||[]);
async function loadRefs(){
 const [s,t]=await Promise.all([api('/api/subjects'),api('/api/teachers')]);state.subjects=list(s);state.teachers=list(t);
 $('subject-total').textContent=state.subjects.length;$('teacher-total').textContent=state.teachers.length;
 $('subjects-count').textContent=state.subjects.length;$('teachers-count').textContent=state.teachers.length;
 $('subject-id').innerHTML='<option value="">Выберите предмет</option>'+state.subjects.map(x=>`<option value="${x.id}">${esc(x.name)}</option>`).join('');
 $('teacher-id').innerHTML='<option value="">Выберите преподавателя</option>'+state.teachers.map(x=>`<option value="${x.id}">${esc(x.full_name||x.name)}</option>`).join('');
 $('subjects').innerHTML=state.subjects.map(x=>`<div class="entity"><span class="entity-icon">▤</span><div><b>${esc(x.name)}</b><small>${esc(x.description||'Описание не указано')}</small></div></div>`).join('')||'<p class="empty">Предметов пока нет</p>';
 $('teachers').innerHTML=state.teachers.map(x=>`<div class="entity"><span class="entity-icon">♙</span><div><b>${esc(x.full_name||x.name)}</b><small>${esc(x.email||'Контакты не указаны')}</small></div></div>`).join('')||'<p class="empty">Преподавателей пока нет</p>';
}
async function loadLessons(){
 try{const j=await api('/api/lessons?date='+encodeURIComponent($('date').value));state.lessons=list(j);renderLessons()}
 catch(e){$('lessons').innerHTML=`<tr><td colspan="6" class="empty">${esc(e.message)}. Проверьте сервер и базу данных.</td></tr>`}
}
function renderLessons(){
 const rows=[...state.lessons].sort((a,b)=>tm(a.start_time).localeCompare(tm(b.start_time)));
 $('total').textContent=rows.length;$('day-count').textContent=`${rows.length} занятий`;
 $('date-label').textContent=new Intl.DateTimeFormat('ru-RU',{weekday:'long',day:'numeric',month:'long',year:'numeric'}).format(new Date($('date').value+'T12:00:00'));
 $('footnote').textContent=rows.length?`Показано занятий: ${rows.length}`:'На выбранную дату занятий нет';
 $('lessons').innerHTML=rows.length?rows.map(x=>`<tr><td>${esc(tm(x.start_time))} – ${esc(tm(x.end_time))}</td><td><div class="subject">${esc(x.subject_name||'Предмет')}</div><div class="desc">${esc(x.subject_description||'')}</div></td><td>${esc(x.teacher_name||'—')}</td><td><span class="room">${esc(x.room||'—')}</span></td><td class="note">${esc(x.notes||'—')}</td><td><div class="actions-row"><button class="mini" data-edit="${x.id}" title="Изменить">✎</button><button class="mini del" data-del="${x.id}" title="Удалить">×</button></div></td></tr>`).join(''):'<tr><td colspan="6" class="empty">✧<br><br>На этот день занятий нет. Добавьте первое занятие.</td></tr>';
}
function openModal(x=null){state.editId=x?x.id:null;$('modal-title').textContent=x?'Редактировать занятие':'Новое занятие';$('save').textContent=x?'Сохранить изменения':'Сохранить занятие';$('subject-id').value=x?.subject_id??'';$('teacher-id').value=x?.teacher_id??'';$('lesson-date').value=x?.lesson_date||$('date').value;$('start').value=tm(x?.start_time);$('end').value=tm(x?.end_time);$('room').value=x?.room||'';$('notes').value=x?.notes||'';$('error').textContent='';$('modal').classList.add('open')}
function closeModal(){$('modal').classList.remove('open');$('form').reset();state.editId=null}
async function save(e){e.preventDefault();const d={subject_id:+$('subject-id').value,teacher_id:+$('teacher-id').value,lesson_date:$('lesson-date').value,start_time:$('start').value,end_time:$('end').value,room:$('room').value.trim(),notes:$('notes').value.trim()};if(d.end_time<=d.start_time){$('error').textContent='Время окончания должно быть позже времени начала.';return}
 try{if(state.editId){await api('/api/lessons/'+state.editId,{method:'PUT',body:JSON.stringify(d)});toast('Изменения сохранены')}else{await api('/api/lessons',{method:'POST',body:JSON.stringify(d)});toast('Занятие добавлено')}closeModal();$('date').value=d.lesson_date;await loadLessons()}catch(err){$('error').textContent=err.message}}
async function removeLesson(id){const x=state.lessons.find(a=>+a.id===+id);if(!confirm(`Удалить занятие «${x?.subject_name||''}»?`))return;try{await api('/api/lessons/'+id,{method:'DELETE'});toast('Занятие удалено');await loadLessons()}catch(e){toast(e.message)}}
function section(name){document.querySelectorAll('.page').forEach(x=>x.classList.remove('active'));$('page-'+name).classList.add('active');document.querySelectorAll('.nav-item').forEach(x=>x.classList.toggle('active',x.dataset.section===name));$('crumb').textContent={schedule:'Расписание',subjects:'Предметы',teachers:'Преподаватели'}[name]}
function moveDate(n){const d=new Date($('date').value+'T12:00:00');d.setDate(d.getDate()+n);$('date').value=iso(d);loadLessons()}
document.addEventListener('DOMContentLoaded',async()=>{
 $('date').value=today();document.querySelectorAll('.nav-item').forEach(b=>b.onclick=()=>section(b.dataset.section));
 $('date').onchange=loadLessons;$('prev').onclick=()=>moveDate(-1);$('next').onclick=()=>moveDate(1);$('today').onclick=()=>{$('date').value=today();loadLessons()};$('refresh').onclick=loadLessons;
 $('add').onclick=()=>openModal();$('x').onclick=$('cancel').onclick=closeModal;$('modal').onclick=e=>{if(e.target===$('modal'))closeModal()};$('form').onsubmit=save;
 $('lessons').onclick=e=>{const a=e.target.closest('[data-edit]'),b=e.target.closest('[data-del]');if(a)openModal(state.lessons.find(x=>+x.id===+a.dataset.edit));if(b)removeLesson(b.dataset.del)};
 try{await loadRefs();await loadLessons()}catch(e){toast('Не удалось загрузить справочники: '+e.message)}
});
