const loading=document.querySelector('#loading');
document.querySelector('#retry').addEventListener('click',()=>location.reload());
const observer=new MutationObserver(()=>{if(document.querySelector('#root').children.length){loading.hidden=true;observer.disconnect();}});
observer.observe(document.querySelector('#root'),{childList:true});
try{
 const response=await fetch('./app-config.json');
 if(!response.ok)throw new Error('Application configuration unavailable');
 const config=await response.json();
 const {mount}=await import('https://cdn.jsdelivr.net/npm/@stlite/browser@0.85.1/build/stlite.js');
 mount(config,document.querySelector('#root'));
}catch(error){observer.disconnect();loading.hidden=false;document.querySelector('#message').hidden=true;document.querySelector('#error').hidden=false;document.querySelector('#retry').hidden=false;console.error(error);}
