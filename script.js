const STORAGE_KEY = "employly_employees_v1";
const starterEmployees = [
  {id:"e1",name:"Aarav Mehta",email:"aarav@example.com",department:"Engineering",role:"Frontend Developer",status:"Active"},
  {id:"e2",name:"Diya Kapoor",email:"diya@example.com",department:"Human Resources",role:"HR Executive",status:"Active"},
  {id:"e3",name:"Rohan Verma",email:"rohan@example.com",department:"Finance",role:"Accountant",status:"On Leave"},
  {id:"e4",name:"Ananya Singh",email:"ananya@example.com",department:"Marketing",role:"Marketing Associate",status:"Active"}
];
let employees = loadEmployees();
const $ = id => document.getElementById(id);
function loadEmployees(){try{const data=localStorage.getItem(STORAGE_KEY);return data?JSON.parse(data):starterEmployees;}catch{return starterEmployees;}}
function save(){localStorage.setItem(STORAGE_KEY,JSON.stringify(employees));}
function initials(name){return name.trim().split(/\s+/).slice(0,2).map(part=>part[0]).join("").toUpperCase();}
function escapeHTML(value){return String(value).replace(/[&<>"']/g,ch=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));}
function render(){
  const query=$("searchInput").value.trim().toLowerCase(), department=$("departmentFilter").value;
  const filtered=employees.filter(e=>(!department||e.department===department)&&[e.name,e.email,e.role,e.department].some(v=>v.toLowerCase().includes(query)));
  $("employeeRows").innerHTML=filtered.map(e=>`<tr>
    <td><div class="person"><span class="person-avatar">${escapeHTML(initials(e.name))}</span><span>${escapeHTML(e.name)}<small>${escapeHTML(e.email)}</small></span></div></td>
    <td>${escapeHTML(e.department)}</td><td>${escapeHTML(e.role)}</td>
    <td><span class="pill ${e.status==="On Leave"?"leave":e.status==="Inactive"?"inactive":""}">${escapeHTML(e.status)}</span></td>
    <td><div class="actions"><button class="action" data-edit="${e.id}">Edit</button><button class="action delete" data-delete="${e.id}">Delete</button></div></td>
  </tr>`).join("");
  $("emptyState").hidden=filtered.length!==0;
  $("resultCount").textContent=`Showing ${filtered.length} of ${employees.length} employees`;
  $("totalCount").textContent=employees.length;
  $("departmentCount").textContent=new Set(employees.map(e=>e.department)).size;
  $("activeCount").textContent=employees.filter(e=>e.status==="Active").length;
  const selected=$("departmentFilter").value;
  const departments=[...new Set(employees.map(e=>e.department))].sort();
  $("departmentFilter").innerHTML='<option value="">All departments</option>'+departments.map(d=>`<option value="${escapeHTML(d)}">${escapeHTML(d)}</option>`).join("");
  $("departmentFilter").value=departments.includes(selected)?selected:"";
}
function openModal(employee){
  $("employeeForm").reset();$("employeeId").value=employee?.id||"";
  $("modalTitle").textContent=employee?"Edit employee":"Add employee";
  if(employee){$("name").value=employee.name;$("email").value=employee.email;$("department").value=employee.department;$("role").value=employee.role;$("status").value=employee.status;}
  $("modalBackdrop").hidden=false;$("name").focus();
}
function closeModal(){$("modalBackdrop").hidden=true;}
$("addButton").addEventListener("click",()=>openModal());
$("addTop").addEventListener("click",()=>openModal());
$("closeModal").addEventListener("click",closeModal);
$("cancelButton").addEventListener("click",closeModal);
$("modalBackdrop").addEventListener("click",event=>{if(event.target===$("modalBackdrop"))closeModal();});
$("searchInput").addEventListener("input",render);
$("departmentFilter").addEventListener("change",render);
$("employeeRows").addEventListener("click",event=>{
  const edit=event.target.closest("[data-edit]"), del=event.target.closest("[data-delete]");
  if(edit){const employee=employees.find(e=>e.id===edit.dataset.edit);if(employee)openModal(employee);}
  if(del){const employee=employees.find(e=>e.id===del.dataset.delete);if(employee&&confirm(`Delete ${employee.name} from the directory?`)){employees=employees.filter(e=>e.id!==employee.id);save();render();}}
});
$("employeeForm").addEventListener("submit",event=>{
  event.preventDefault();
  const id=$("employeeId").value;
  const employee={id:id||`e${Date.now()}`,name:$("name").value.trim(),email:$("email").value.trim(),department:$("department").value,role:$("role").value.trim(),status:$("status").value};
  const duplicate=employees.some(e=>e.email.toLowerCase()===employee.email.toLowerCase()&&e.id!==id);
  if(duplicate){alert("An employee with this email address already exists.");return;}
  if(id){employees=employees.map(e=>e.id===id?employee:e);}else{employees.unshift(employee);}
  save();render();closeModal();
});
document.addEventListener("keydown",event=>{if(event.key==="Escape"&&!$("modalBackdrop").hidden)closeModal();});
render();