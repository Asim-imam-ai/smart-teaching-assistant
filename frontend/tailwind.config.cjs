/** @type {import('tailwindcss').Config} */
module.exports = {
 content: ['./index.html','./src/**/*.{ts,tsx}'], theme: { extend: {
  colors: { ink:'#16213a', brand:{50:'#f0f4ff',100:'#e0eaff',200:'#b9caff',500:'#4866d7',600:'#3653bc',700:'#2b408f'} },
  boxShadow:{card:'0 5px 26px rgba(19,39,72,.05)'}, borderRadius:{xl:'1rem', '2xl':'1.3rem'},
  fontFamily: { sans: ['Inter','ui-sans-serif','system-ui','sans-serif'] }
 }}, plugins: []
};
