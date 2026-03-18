function sideNav(){
    var Element = document.getElementById("sideNav");
    Element.classList.toggle("open")
}
function openNav() {
    element = document.getElementById("mySidenav");
    element.classList.toggle("open")
}
function toggleSidebar() {
  const sidebar = document.getElementById("appSidebar");
  const apps = document.getElementById("sidebarApps");
  sidebar.classList.toggle("open");
  apps.classList.toggle("open");
}
