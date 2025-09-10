const $$ = (s,r=document)=>r.querySelector(s);
const $$$ = (s,r=document)=>Array.from(r.querySelectorAll(s));
const fmtILS = n => '₪' + Number(n||0).toLocaleString('he-IL',{minimumFractionDigits:2, maximumFractionDigits:2});

async function api(path, opts={}){
  const res = await fetch(path, {headers:{'Content-Type':'application/json'}, ...opts});
  if(!res.ok) throw new Error(await res.text());
  const ct = res.headers.get('content-type')||'';
  return ct.includes('application/json') ? res.json() : res.text();
}

function setupQuickMenus(){
  $$$('.quick > button').forEach(b=>{
    b.addEventListener('click', e=>{
      e.stopPropagation();
      const q = b.parentElement; q.classList.toggle('open');
      $$$('.quick').forEach(o=>{ if(o!==q) o.classList.remove('open'); });
    });
  });
  document.addEventListener('click', ()=>$$$('.quick').forEach(q=>q.classList.remove('open')));
}

/* ---------------- Dashboard ---------------- */
async function loadDashboard(){
  // KPIs
  const s = await api('/api/dashboard/summary');
  $$('#kpiWork').textContent = fmtILS(s.work_value);
  $$('#kpiPaid').textContent = fmtILS(s.paid);
  $$('#kpiOwed').textContent = fmtILS(s.unpaid);

  // Today
  const t = await api('/api/dashboard/today');
  $$('#todayCount').textContent = t.count;
  const tb = $$('#todayTable tbody');
  tb.innerHTML = '';
  t.items.forEach(a=>{
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${a.patient_id}</td><td>${a.doctor_id}</td><td>${a.service}</td><td>${new Date(a.start_at).toLocaleTimeString('he-IL',{hour:'2-digit',minute:'2-digit'})}</td><td>${a.status}</td>`;
    tb.appendChild(tr);
  });

  // Heatmap for current month
  const d = new Date();
  const from = new Date(d.getFullYear(), d.getMonth(), 1);
  const to = new Date(d.getFullYear(), d.getMonth()+1, 0);
  const arr = await api(`/api/appointments/day_counts?date_from=${from.toISOString().slice(0,10)}&date_to=${to.toISOString().slice(0,10)}`);
  const map = new Map(arr.map(x=>[x.date, x.count]));
  const hm = $$('#heatmap');
  hm.innerHTML = '';
  const days = to.getDate();
  for(let i=1;i<=days;i++){
    const key = `${from.getFullYear()}-${String(from.getMonth()+1).padStart(2,'0')}-${String(i).padStart(2,'0')}`;
    const c = map.get(key) || 0;
    const div = document.createElement('div');
    div.className='day'; div.dataset.c = c>=8?8:c>=5?5:c>=3?3:c>=1?1:0;
    div.title = `תאריך ${i}.${from.getMonth()+1}.${from.getFullYear()} • ${c} תורים`;
    div.textContent = i;
    hm.appendChild(div);
  }
}

/* ---------------- Patients ---------------- */
async function loadPatientsPage(){
  const list = $$('#patientsList');
  const search = $$('#patientSearch');
  const profile = $$('#profilePanel');
  const formModal = $$('#patientModal');
  const form = $$('#patientForm');
  const openAdd = $$('#openAddPatient');
  const closeModal = $$('#closePatientModal');

  async function fill(q=''){
    const rows = await api('/api/patients'+(q?`?q=${encodeURIComponent(q)}`:''));
    list.innerHTML = '';
    rows.forEach(p=>{
      const li = document.createElement('li');
      li.textContent = `${p.national_id} — ${p.full_name}`;
      li.onclick = ()=>showProfile(p.id);
      list.appendChild(li);
    });
  }
  async function showProfile(id){
    const data = await api(`/api/patients/${id}/profile`);
    const p = data.patient;
    const ap = data.appointments;
    profile.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center">
        <h3 style="margin:0">${p.full_name} <span class="badge">${p.national_id}</span></h3>
        <div>
          <button class="btn secondary" id="editBtn">עריכת פרטים</button>
        </div>
      </div>
      <div style="margin:8px 0">טלפון: ${p.phone}${p.email? ' · אימייל: '+p.email : ''}</div>
      <div class="row">
        <div class="col card kpi"><span>סה״כ עלות טיפולים</span><strong>${fmtILS(data.total_cost)}</strong></div>
        <div class="col card kpi ok"><span>שולם</span><strong>${fmtILS(data.total_paid)}</strong></div>
        <div class="col card kpi warn"><span>חוב</span><strong>${fmtILS(data.total_owed)}</strong></div>
      </div>
      <div class="card" style="margin-top:10px">
        <h4 style="margin:0 0 8px">היסטוריית תורים</h4>
        <table class="table">
          <thead><tr><th>תאריך</th><th>רופא</th><th>טיפול</th><th class="num">עלות</th><th>סטטוס</th></tr></thead>
          <tbody>
            ${ap.map(a=>`<tr><td>${new Date(a.date).toLocaleString('he-IL')}</td><td>${a.doctor_name}</td><td>${a.service}</td><td class="num">${fmtILS(a.price)}</td><td>${a.status}</td></tr>`).join('')}
          </tbody>
        </table>
      </div>
    `;
    $$('#editBtn', profile).onclick = async ()=>{
      const pt = await api(`/api/patients/${p.id}`);
      form.reset();
      form.elements.id.value = pt.id;
      form.elements.full_name.value = pt.full_name||'';
      form.elements.national_id.value = pt.national_id||'';
      form.elements.phone.value = pt.phone||'';
      form.elements.email.value = pt.email||'';
      form.elements.notes.value = pt.notes||'';
      formModal.classList.add('show');
    };
  }

  // modal controls
  openAdd.onclick = ()=>{
    form.reset(); form.elements.id.value = '';
    formModal.classList.add('show');
  };
  closeModal.onclick = ()=> formModal.classList.remove('show');

  form.addEventListener('submit', async e=>{
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form).entries());
    const payload = { full_name:data.full_name, national_id:data.national_id, phone:data.phone, email:data.email||null, notes:data.notes||null };
    if(data.id){
      await api('/api/patients/'+data.id, {method:'PATCH', body:JSON.stringify(payload)});
    }else{
      await api('/api/patients', {method:'POST', body:JSON.stringify(payload)});
    }
    formModal.classList.remove('show');
    fill(search.value.trim());
  });

  $$('#deletePatient').addEventListener('click', async ()=>{
    const id = form.elements.id.value;
    if(!id) return;
    if(!confirm('למחוק מטופל?')) return;
    await api('/api/patients/'+id, {method:'DELETE'});
    formModal.classList.remove('show');
    profile.innerHTML = '';
    fill(search.value.trim());
  });

  search.addEventListener('input', e=>fill(e.target.value));
  fill();
}

/* ---------------- Doctors ---------------- */
async function loadDoctorsPage(){
  const list = $$('#doctorsList');
  const form = $$('#doctorForm');

  async function refresh(){
    const rows = await api('/api/doctors');
    list.innerHTML = '';
    rows.forEach(d=>{
      const li = document.createElement('li');
      li.textContent = `${d.full_name} ${d.specialty? '— '+d.specialty : ''}`;
      li.onclick = ()=>{
        form.reset();
        form.elements.id.value = d.id;
        form.elements.full_name.value = d.full_name||'';
        form.elements.phone.value = d.phone||'';
        form.elements.email.value = d.email||'';
        form.elements.specialty.value = d.specialty||'';
        form.elements.notes.value = d.notes||'';
      };
      list.appendChild(li);
    });
  }

  form.addEventListener('submit', async e=>{
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form).entries());
    const payload = { full_name:data.full_name, phone:data.phone||null, email:data.email||null, specialty:data.specialty||null, notes:data.notes||null };
    if(data.id) await api('/api/doctors/'+data.id,{method:'PATCH', body:JSON.stringify(payload)});
    else await api('/api/doctors',{method:'POST', body:JSON.stringify(payload)});
    form.reset();
    refresh();
  });

  $$('#deleteDoctor').addEventListener('click', async ()=>{
    const id = form.elements.id.value;
    if(!id) return;
    if(!confirm('למחוק רופא?')) return;
    await api('/api/doctors/'+id,{method:'DELETE'});
    form.reset();
    refresh();
  });

  refresh();
}

/* ---------------- Appointments ---------------- */
async function loadAppointmentsPage(){
  const ptSel = $$('#apptPatient');
  const drSel = $$('#apptDoctor');
  const form = $$('#apptForm');
  const tabBtns = $$$('.appt-tabs button');
  const tableBody = $$('#apptTable tbody');

  // preload dropdowns
  const pts = await api('/api/patients');
  pts.forEach(p=>{
    const o=document.createElement('option'); o.value=p.id; o.textContent=`${p.national_id} — ${p.full_name}`;
    ptSel.appendChild(o);
  });
  const drs = await api('/api/doctors');
  drs.forEach(d=>{
    const o=document.createElement('option'); o.value=d.id; o.textContent=d.full_name;
    drSel.appendChild(o);
  });

  async function refresh(status='pending'){
    const rows = await api('/api/appointments?status='+status);
    tableBody.innerHTML='';
    rows.forEach(r=>{
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td>${r.id}</td>
        <td>${r.patient_id}</td>
        <td>${r.doctor_id}</td>
        <td>${r.service}</td>
        <td class="num">${fmtILS(r.price)}</td>
        <td>${new Date(r.start_at).toLocaleString('he-IL')}</td>
        <td>${r.status}</td>
        <td>
          <button class="btn ok" data-act="arrived" data-id="${r.id}">הגיע</button>
          <button class="btn secondary" data-act="no_show" data-id="${r.id}">לא הגיע</button>
          <button class="btn warn" data-act="cancel" data-id="${r.id}">ביטול</button>
        </td>`;
      tableBody.appendChild(tr);
    });
  }

  form.addEventListener('submit', async e=>{
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form).entries());
    data.patient_id = parseInt(data.patient_id,10);
    data.doctor_id = parseInt(data.doctor_id,10);
    data.price = parseFloat(data.price||'0');
    await api('/api/appointments',{method:'POST', body:JSON.stringify(data)});
    form.reset();
    refresh('pending');
  });

  tableBody.addEventListener('click', async e=>{
    const b = e.target.closest('button'); if(!b) return;
    const id = b.dataset.id, act=b.dataset.act;
    await api(`/api/appointments/${id}/${act}`, {method:'POST'});
    refresh('pending');
  });

  tabBtns.forEach(btn=>{
    btn.addEventListener('click', ()=>{
      tabBtns.forEach(t=>t.classList.remove('ok'));
      btn.classList.add('ok');
      refresh(btn.dataset.status);
    });
  });

  refresh('pending');
}

/* ---------------- Payments ---------------- */
async function loadPaymentsPage(){
  const ptSel = $$('#payPatient');
  const methodSel = $$('#payMethod');
  const form = $$('#payForm');
  const tb = $$('#payTable tbody');

  // cache patients for name lookup
  const pts = await api('/api/patients'); const map = new Map(pts.map(p=>[p.id, `${p.national_id} — ${p.full_name}`]));
  pts.forEach(p=>{
    const o=document.createElement('option'); o.value=p.id; o.textContent=`${p.national_id} — ${p.full_name}`;
    ptSel.appendChild(o);
  });

  function toggleMethodFields(){
    const m = methodSel.value;
    $$$('[data-field]').forEach(el=>el.style.display='none');
    if(m==='credit'){ $$$('[data-field="receipt"]').forEach(el=>el.style.display='block'); }
    if(m==='cheque'){ $$$('[data-field="cheque"]').forEach(el=>el.style.display='block'); }
  }
  methodSel.addEventListener('change', toggleMethodFields); toggleMethodFields();

  async function refresh(){
    const rows = await api('/api/payments');
    tb.innerHTML='';
    rows.forEach(r=>{
      const tr = document.createElement('tr');
      tr.innerHTML = `<td>${r.id}</td><td>${map.get(r.patient_id)||r.patient_id}</td><td>${r.method}</td><td>${new Date(r.created_at).toLocaleString('he-IL')}</td><td class="num">${fmtILS(r.amount)}</td>`;
      tb.appendChild(tr);
    });
  }

  form.addEventListener('submit', async e=>{
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form).entries());
    data.patient_id = parseInt(data.patient_id,10);
    data.amount = parseFloat(data.amount||'0');
    if(data.method==='credit' && !data.receipt_no) { alert('חובה להזין אסמכתא באשראי'); return; }
    if(data.method==='cheque' && (!data.cheque_no || !data.bank_no || !data.branch_no || !data.account_no || !data.due_date)) { alert('חסר מידע צ׳ק'); return; }
    await api('/api/payments',{method:'POST', body:JSON.stringify(data)});
    form.reset(); toggleMethodFields(); refresh();
  });

  refresh();
}

/* ---------------- boot ---------------- */
document.addEventListener('DOMContentLoaded', ()=>{
  setupQuickMenus();
  const p = location.pathname;
  if(p.endsWith('/index.html')) loadDashboard();
  if(p.endsWith('/patients.html')) loadPatientsPage();
  if(p.endsWith('/doctors.html')) loadDoctorsPage();
  if(p.endsWith('/appointments.html')) loadAppointmentsPage();
  if(p.endsWith('/payments.html')) loadPaymentsPage();
});
