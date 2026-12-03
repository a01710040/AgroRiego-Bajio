// ===== 1. CONFIGURACIÓN =====
// El token y el login del dueño se leen de "config.js" (copia de config_example.js).
// config.js está en .gitignore: NO se sube a GitHub.
// Si no existe config.js, la app funciona en MODO PRUEBA (datos inventados).
const CONFIG = window.AGRO_CONFIG || {};
const TOKEN = CONFIG.TOKEN || "";
const DISPOSITIVO = "agroriego-esp32";   // Igual que DEVICE_LABEL en el ESP32
const VARIABLE = "humedad_suelo";        // Igual que la variable que envía el ESP32

// Datos de acceso del dueño (DEMOSTRATIVO: este login vive en el navegador,
// no protege los datos; para un producto real se necesita un servidor).
const USUARIO = CONFIG.USUARIO || "dueno";
const CONTRASENA = CONFIG.CONTRASENA || "cambia-esto";

// Límites recomendados para cada cultivo
const cultivos = {
  "Maíz":    { seco: 30, saturado: 70 },
  "Sorgo":   { seco: 25, saturado: 65 },
  "Fresa":   { seco: 45, saturado: 80 },
  "Brócoli": { seco: 40, saturado: 75 }
};

// Lo que eligió el usuario
let rol = "";   // "dueno" o "invitado"
let ajustes = { parcela: "Lote Norte", cultivo: "Maíz", seco: 30, saturado: 70 };


// ===== 2. LOGIN =====
function iniciarComoDueno() {
  let usuario = document.getElementById("input-usuario").value;
  let contrasena = document.getElementById("input-contrasena").value;

  if (usuario === USUARIO && contrasena === CONTRASENA) {
    entrar("dueno");
  } else {
    document.getElementById("error-login").classList.remove("oculta");
  }
}

function iniciarComoInvitado() {
  entrar("invitado");
}

function entrar(nuevoRol) {
  rol = nuevoRol;
  sessionStorage.setItem("agroriego-rol", rol);

  document.getElementById("login").classList.add("oculta");
  document.getElementById("app").classList.remove("oculta");
  document.getElementById("error-login").classList.add("oculta");

  // El invitado no ve el botón de Ajustes
  document.getElementById("btn-ajustes").classList.toggle("oculta", rol === "invitado");

  mostrarSeccion("inicio");
  leerSensor();
}

function cerrarSesion() {
  rol = "";
  sessionStorage.removeItem("agroriego-rol");
  document.getElementById("input-contrasena").value = "";
  document.getElementById("app").classList.add("oculta");
  document.getElementById("login").classList.remove("oculta");
}


// ===== 3. MENÚ =====
function mostrarSeccion(nombre) {
  // El invitado no puede entrar a Ajustes
  if (nombre === "ajustes" && rol !== "dueno") {
    return;
  }

  let secciones = ["inicio", "historial", "ajustes"];

  for (let i = 0; i < secciones.length; i++) {
    let activa = (secciones[i] === nombre);
    document.getElementById(secciones[i]).classList.toggle("oculta", !activa);
    document.getElementById("btn-" + secciones[i]).classList.toggle("activo", activa);
  }

  if (nombre === "historial") {
    cargarHistorial(24);
  }
}


// ===== 4. PEDIR LECTURAS =====
// Devuelve una lista [{ valor, fecha }] de la más vieja a la más nueva
async function pedirLecturas(horas) {
  let desde = Date.now() - horas * 3600000;

  // Modo prueba: datos inventados
  if (TOKEN === "") {
    let lista = [];
    let valor = 50;
    for (let i = 0; i < 40; i++) {
      valor = valor + Math.round(Math.random() * 6 - 3);
      lista.push({ valor: valor, fecha: desde + i * (horas * 3600000 / 39) });
    }
    return lista;
  }

  // Modo real: Ubidots
  let url = "https://industrial.api.ubidots.com/api/v1.6/devices/" + DISPOSITIVO + "/" + VARIABLE +
            "/values/?page_size=1000&start=" + desde;
  let respuesta = await fetch(url, { headers: { "X-Auth-Token": TOKEN } });
  let datos = await respuesta.json();

  let lista = [];
  for (let i = datos.results.length - 1; i >= 0; i--) {
    lista.push({ valor: Math.round(datos.results[i].value), fecha: datos.results[i].timestamp });
  }
  return lista;
}


// ===== 5. INICIO =====
async function leerSensor() {
  let medidor = document.getElementById("medidor");
  let mensaje = document.getElementById("mensaje");

  try {
    let lecturas = await pedirLecturas(1);
    let ultima = lecturas[lecturas.length - 1];
    let minutos = ultima ? (Date.now() - ultima.fecha) / 60000 : 999;

    // Si no hay datos o son muy viejos, no hay señal
    if (minutos > 15) {
      medidor.className = "medidor sin-senal";
      mensaje.textContent = "📡 Sin señal del sensor";
      return;
    }

    let estado = estadoDeHumedad(ultima.valor);
    medidor.className = "medidor " + estado;
    document.getElementById("valor-humedad").textContent = ultima.valor + " %";
    document.getElementById("texto-ultima").textContent = "Última lectura: hace " + Math.round(minutos) + " min";

    if (estado === "seco") {
      mensaje.textContent = "⚠️ Suelo seco, conviene regar";
    } else if (estado === "saturado") {
      mensaje.textContent = "💧 Suelo saturado, no riegues";
    } else {
      mensaje.textContent = "✅ Humedad adecuada";
    }

    dibujarGrafica("grafica-mini", lecturas);

  } catch (error) {
    medidor.className = "medidor sin-senal";
    mensaje.textContent = "📡 No se pudo conectar con Ubidots";
  }
}

function estadoDeHumedad(valor) {
  if (valor <= ajustes.seco) return "seco";
  if (valor >= ajustes.saturado) return "saturado";
  return "adecuado";
}


// ===== 6. HISTORIAL =====
async function cargarHistorial(horas) {
  // Marcar el botón elegido
  let periodos = [1, 24, 168];
  for (let i = 0; i < periodos.length; i++) {
    document.getElementById("periodo-" + periodos[i]).classList.toggle("activo", periodos[i] === horas);
  }

  let lecturas = await pedirLecturas(horas);
  if (lecturas.length === 0) return;

  // Promedio, máximo y mínimo
  let suma = 0;
  let maximo = lecturas[0].valor;
  let minimo = lecturas[0].valor;
  for (let i = 0; i < lecturas.length; i++) {
    suma = suma + lecturas[i].valor;
    if (lecturas[i].valor > maximo) maximo = lecturas[i].valor;
    if (lecturas[i].valor < minimo) minimo = lecturas[i].valor;
  }

  document.getElementById("stat-promedio").textContent = Math.round(suma / lecturas.length) + " %";
  document.getElementById("stat-maximo").textContent = maximo + " %";
  document.getElementById("stat-minimo").textContent = minimo + " %";

  dibujarGrafica("grafica-historial", lecturas);
}


// ===== 7. DIBUJAR GRÁFICA =====
function dibujarGrafica(idSvg, lecturas) {
  let puntos = "";
  // Con una sola lectura se dibuja una línea plana (evita dividir entre cero)
  let divisor = Math.max(lecturas.length - 1, 1);

  for (let i = 0; i < lecturas.length; i++) {
    let x = (i / divisor) * 590 + 5;
    let y = 200 - (lecturas[i].valor / 100) * 200;
    puntos = puntos + x + "," + y + " ";
  }
  if (lecturas.length === 1) {
    puntos = puntos + "595," + (200 - (lecturas[0].valor / 100) * 200);
  }

  document.getElementById(idSvg).innerHTML =
    "<line x1='0' y1='100' x2='600' y2='100' stroke='#E4EEE6' stroke-width='2'/>" +
    "<polyline points='" + puntos + "' fill='none' stroke='#2F7D4F' stroke-width='4' stroke-linejoin='round'/>";
}


// ===== 8. AJUSTES =====
function cambiarCultivo() {
  let cultivo = document.getElementById("select-cultivo").value;
  document.getElementById("input-seco").value = cultivos[cultivo].seco;
  document.getElementById("input-saturado").value = cultivos[cultivo].saturado;
}

function guardarAjustes() {
  if (rol !== "dueno") {
    return;
  }

  let seco = Number(document.getElementById("input-seco").value);
  let saturado = Number(document.getElementById("input-saturado").value);

  // Revisar que los límites tengan sentido
  if (seco >= saturado) {
    document.getElementById("error").classList.remove("oculta");
    return;
  }
  document.getElementById("error").classList.add("oculta");

  ajustes.parcela = document.getElementById("input-parcela").value;
  ajustes.cultivo = document.getElementById("select-cultivo").value;
  ajustes.seco = seco;
  ajustes.saturado = saturado;

  localStorage.setItem("agroriego", JSON.stringify(ajustes));
  ponerNombreParcela();
  leerSensor();

  // Mostrar "Guardado" un momento
  let aviso = document.getElementById("guardado");
  aviso.classList.remove("oculta");
  setTimeout(function () { aviso.classList.add("oculta"); }, 2000);
}

function cargarAjustes() {
  let guardado = localStorage.getItem("agroriego");
  if (guardado) {
    ajustes = JSON.parse(guardado);
  }

  document.getElementById("input-parcela").value = ajustes.parcela;
  document.getElementById("select-cultivo").value = ajustes.cultivo;
  document.getElementById("input-seco").value = ajustes.seco;
  document.getElementById("input-saturado").value = ajustes.saturado;
  ponerNombreParcela();
}

function ponerNombreParcela() {
  document.getElementById("texto-parcela").textContent = ajustes.parcela + " · " + ajustes.cultivo;
}


// ===== 9. ARRANQUE =====
cargarAjustes();

// Actualiza cada 10 segundos (igual que el envío del ESP32)
setInterval(function () {
  if (rol !== "") leerSensor();
}, 10000);

// Si ya había una sesión abierta en esta pestaña, se mantiene
let rolGuardado = sessionStorage.getItem("agroriego-rol");
if (rolGuardado) {
  entrar(rolGuardado);
}
