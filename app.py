import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'super_secret_key_carbon_selva'
DB_NAME = 'inventario_v5.db'

# ==========================================
# 1. GENERADOR AUTOMÁTICO DE ARCHIVOS WEB
# ==========================================
def crear_entorno_web():
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('templates', exist_ok=True)

    # --- CSS PRINCIPAL ---
    with open('static/css/style.css', 'w', encoding='utf-8') as f:
        f.write('''
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
        body { font-family: 'Inter', sans-serif; background-color: #f1f5f9; color: #334155; }
        .sidebar { background-color: #ffffff; min-height: 100vh; color: #0f172a; padding-top: 20px; border-right: 1px solid #e2e8f0; }
        .sidebar-brand { font-weight: 800; font-size: 1.5rem; color: #0f172a; text-align: center; margin-bottom: 30px; letter-spacing: 1px; }
        .nav-link { color: #64748b; margin: 5px 15px; border-radius: 8px; transition: all 0.3s ease; padding: 12px 20px; font-weight: 600; }
        .nav-link:hover, .nav-link.active { background-color: #3b82f6; color: white; }
        .nav-link i { margin-right: 10px; width: 20px; text-align: center; }
        .card { border: none; border-radius: 15px; box-shadow: 0 10px 15px -3px rgba(0,0,0,0.05); transition: transform 0.2s; background: #fff; }
        .card:hover { transform: translateY(-3px); }
        .card-title { color: #64748b; font-size: 0.9rem; font-weight: 700; text-transform: uppercase; }
        .card-value { font-size: 2rem; font-weight: 700; color: #0f172a; }
        .table-wrapper { background: white; border-radius: 15px; padding: 20px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); }
        .table thead th { border-bottom: 2px solid #e2e8f0; color: #64748b; font-weight: 600; text-transform: uppercase; font-size: 0.85rem; }
        .table tbody td { vertical-align: middle; color: #1e293b; font-weight: 500; }
        .btn-primary { background-color: #3b82f6; border: none; padding: 10px 25px; border-radius: 8px; font-weight: 600; }
        .btn-primary:hover { background-color: #2563eb; }
        .form-control, .form-select { border-radius: 8px; padding: 12px 15px; border: 1px solid #cbd5e1; }
        .form-control:focus { border-color: #3b82f6; box-shadow: 0 0 0 0.25rem rgba(59, 130, 246, 0.25); }
        .val-danger { color: #ef4444; font-weight: bold; }
        .val-primary { color: #3b82f6; font-weight: bold; }
        .val-success { color: #10b981; font-weight: bold; }

        /* ================= TABS ANIMADOS (NUEVO REGISTRO) ================= */
        .nav-pills { 
            background: #f1f5f9; 
            padding: 8px; 
            border-radius: 15px; 
            display: inline-flex; 
            gap: 5px; 
            margin-bottom: 25px;
        }
        .nav-pills .nav-link { 
            color: #64748b; 
            font-weight: 600; 
            border-radius: 10px; 
            padding: 10px 25px; 
            transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1); 
            cursor: pointer;
        }
        .nav-pills .nav-link:hover { 
            color: #3b82f6; 
            background: #e2e8f0; 
        }
        .nav-pills .nav-link.active { 
            background: #3b82f6; 
            color: white; 
            box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4); 
            transform: translateY(-2px); 
        }
        
        .tab-content { 
            overflow: hidden; /* Evita barras de scroll durante la animacion */
            padding-top: 10px; 
        }
        .tab-pane { 
            display: none; 
        }
        /* La magia ocurre aquí: cada vez que la pestaña está activa, inicia la animación */
        .tab-pane.active { 
            display: block; 
            animation: slideInPanel 0.4s cubic-bezier(0.16, 1, 0.3, 1) forwards; 
        }
        
        @keyframes slideInPanel {
            0% { opacity: 0; transform: translateX(50px); }
            100% { opacity: 1; transform: translateX(0); }
        }
        ''')

    # --- HTML BASE ---
    with open('templates/base.html', 'w', encoding='utf-8') as f:
        f.write('''
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Carbon Selva J&B</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
            <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
            <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
        </head>
        <body>
            <div class="d-flex">
                <div class="sidebar" style="width: 280px;">
                    <div class="sidebar-brand">CARBON SELVA</div>
                    <ul class="nav flex-column">
                        <li class="nav-item"><a class="nav-link {% if request.path == '/index' %}active{% endif %}" href="/index"><i class="fas fa-chart-pie"></i> Resumen</a></li>
                        <li class="nav-item"><a class="nav-link {% if request.path == '/nuevo' %}active{% endif %}" href="/nuevo"><i class="fas fa-plus-circle"></i> Nuevo Registro</a></li>
                        <li class="nav-item"><a class="nav-link {% if request.path == '/inventario' %}active{% endif %}" href="/inventario"><i class="fas fa-box-open"></i> Inventario</a></li>
                        <li class="nav-item"><a class="nav-link {% if request.path == '/historial' %}active{% endif %}" href="/historial"><i class="fas fa-history"></i> Historial</a></li>
                        <li class="nav-item"><a class="nav-link {% if request.path == '/clientes' %}active{% endif %}" href="/clientes"><i class="fas fa-users"></i> Clientes</a></li>
                        <li class="nav-item"><a class="nav-link {% if request.path == '/flota' %}active{% endif %}" href="/flota"><i class="fas fa-truck"></i> Flota</a></li>
                        <li class="nav-item"><a class="nav-link {% if request.path == '/trabajadores' %}active{% endif %}" href="/trabajadores"><i class="fas fa-hard-hat"></i> Trabajadores</a></li>
                        <li class="nav-item mt-5"><a class="nav-link text-danger" href="/logout"><i class="fas fa-sign-out-alt"></i> Cerrar Sesión</a></li>
                    </ul>
                </div>
                <div class="flex-grow-1 p-5">
                    <div class="d-flex justify-content-between align-items-center mb-4">
                        <h2 class="fw-bold">{% block titulo %}{% endblock %}</h2>
                        <div class="text-muted"><i class="fas fa-user-circle"></i> Hola, <strong>{{ session.username }}</strong></div>
                    </div>
                    {% block content %}{% endblock %}
                </div>
            </div>
            <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
            {% block scripts %}{% endblock %}
        </body>
        </html>
        ''')

    # --- HTML LOGIN (3D + AZULES/MORADOS) ---
    with open('templates/login.html', 'w', encoding='utf-8') as f:
        f.write('''
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <title>User Login - Carbon Selva</title>
            <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
            <style>
                @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
                * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Poppins', sans-serif; }
                
                body { background: linear-gradient(135deg, #020617 0%, #1e3a8a 50%, #4c1d95 100%); height: 100vh; display: flex; align-items: center; justify-content: center; overflow: hidden; }
                #loader-wrapper { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: #09090b; z-index: 9999; display: flex; flex-direction: column; align-items: center; justify-content: center; transition: opacity 0.8s ease, visibility 0.8s ease; }
                .scene { width: 150px; height: 150px; perspective: 600px; }
                .cube { width: 100%; height: 100%; position: relative; transform-style: preserve-3d; animation: spinCube 3s infinite linear; }
                .face { position: absolute; width: 150px; height: 150px; background: rgba(255, 255, 255, 0.03); border: 2px solid #00f6ff; box-shadow: 0 0 20px rgba(0, 246, 255, 0.6), inset 0 0 30px rgba(59, 130, 246, 0.7); }
                .front  { transform: rotateY(  0deg) translateZ(75px); } .right  { transform: rotateY( 90deg) translateZ(75px); }
                .back   { transform: rotateY(180deg) translateZ(75px); } .left   { transform: rotateY(-90deg) translateZ(75px); }
                .top    { transform: rotateX( 90deg) translateZ(75px); } .bottom { transform: rotateX(-90deg) translateZ(75px); }
                
                @keyframes spinCube { 0% { transform: rotateX(0deg) rotateY(0deg); } 100% { transform: rotateX(360deg) rotateY(360deg); } }
                .loader-text { margin-top: 50px; color: #fff; font-size: 1.2rem; letter-spacing: 5px; text-transform: uppercase; animation: pulseText 1.5s infinite alternate; }
                @keyframes pulseText { 0% { text-shadow: 0 0 10px #00f6ff; } 100% { text-shadow: 0 0 30px #3b82f6, 0 0 10px #fff; } }

                .login-container { width: 850px; height: 500px; background: #ffffff; border-radius: 20px; box-shadow: 0 20px 50px rgba(0,0,0,0.5); display: flex; overflow: hidden; position: relative; opacity: 0; transform: scale(0.9); transition: all 0.8s cubic-bezier(0.175, 0.885, 0.32, 1.275); }
                .login-container.show { opacity: 1; transform: scale(1); }
                .left-panel { flex: 1.2; position: relative; background: #fff; overflow: hidden; }
                .blob-1 { position: absolute; top: -150px; left: -100px; width: 450px; height: 600px; background: linear-gradient(135deg, #1e40af, #6366f1); border-radius: 40% 60% 70% 30% / 40% 50% 60% 50%; transform: rotate(-20deg); }
                .blob-2 { position: absolute; bottom: -80px; left: -50px; width: 250px; height: 250px; background: linear-gradient(135deg, #0284c7, #38bdf8); border-radius: 50% 40% 60% 40% / 60% 50% 40% 50%; }
                .blob-3 { position: absolute; bottom: -100px; right: -20px; width: 250px; height: 250px; background: linear-gradient(135deg, #4338ca, #8b5cf6); border-radius: 40% 50% 30% 60% / 50% 30% 60% 40%; }
                .white-overlay { position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: radial-gradient(circle at 100% 50%, rgba(255,255,255,1) 15%, rgba(255,255,255,0) 60%); }
                .right-panel { flex: 1; padding: 50px 60px; display: flex; flex-direction: column; justify-content: center; background: #fff; z-index: 2; }
                h2 { color: #1e293b; font-weight: 700; font-size: 28px; margin-bottom: 40px; text-align: center; }
                .input-group { position: relative; margin-bottom: 25px; } .input-group i { position: absolute; left: 20px; top: 50%; transform: translateY(-50%); color: #64748b; font-size: 18px; }
                .input-group input { width: 100%; padding: 15px 20px 15px 55px; background: #f1f5f9; border: none; border-radius: 30px; font-size: 14px; color: #334155; outline: none; transition: 0.3s; }
                .input-group input:focus { background: #e2e8f0; box-shadow: inset 0 0 5px rgba(0,0,0,0.05); }
                .btn-login { width: 100%; padding: 15px; margin-top: 10px; background: linear-gradient(to right, #0ea5e9, #3b82f6, #6366f1); border: none; border-radius: 30px; color: white; font-weight: 600; font-size: 16px; letter-spacing: 1px; cursor: pointer; transition: transform 0.2s, box-shadow 0.2s; }
                .btn-login:hover { transform: translateY(-2px); box-shadow: 0 10px 20px rgba(59, 130, 246, 0.4); }
                .links { text-align: center; margin-top: 25px; } .links a { color: #94a3b8; text-decoration: none; font-size: 12px; transition: 0.3s; } .links a:hover { color: #3b82f6; } .links .create-acc { display: block; margin-top: 40px; color: #cbd5e1; }
                .error-msg { text-align: center; color: #ef4444; font-size: 13px; margin-bottom: 15px; font-weight: bold; }
            </style>
        </head>
        <body>
            <div id="loader-wrapper">
                <div class="scene">
                    <div class="cube">
                        <div class="face front"></div><div class="face back"></div>
                        <div class="face right"></div><div class="face left"></div>
                        <div class="face top"></div><div class="face bottom"></div>
                    </div>
                </div>
                <div class="loader-text">Iniciando Sistema</div>
            </div>
            <div class="login-container" id="loginCard">
                <div class="left-panel"><div class="blob-1"></div><div class="blob-2"></div><div class="blob-3"></div><div class="white-overlay"></div></div>
                <div class="right-panel">
                    <h2>User Login</h2>
                    {% if error %}<div class="error-msg">{{ error }}</div>{% endif %}
                    <form method="POST">
                        <div class="input-group"><i class="fas fa-user"></i><input type="text" name="username" placeholder="Username" required autocomplete="off"></div>
                        <div class="input-group"><i class="fas fa-lock"></i><input type="password" name="password" placeholder="Password" required></div>
                        <button type="submit" class="btn-login">LOGIN</button>
                    </form>
                </div>
            </div>
            <script>
                window.addEventListener('load', function() {
                    setTimeout(function() {
                        const loader = document.getElementById('loader-wrapper');
                        const card = document.getElementById('loginCard');
                        loader.style.opacity = '0';
                        loader.style.visibility = 'hidden';
                        card.classList.add('show');
                    }, 2500); 
                });
            </script>
        </body>
        </html>
        ''')

    # --- HTML DASHBOARD ---
    with open('templates/index.html', 'w', encoding='utf-8') as f:
        f.write('''
        {% extends "base.html" %}
        {% block titulo %}Resumen General{% endblock %}
        {% block content %}
        <div class="row g-4">
            <div class="col-md-6"><div class="card p-4"><div class="card-title">Capital en Inventario</div><div class="card-value text-success">S/ {{ val_inv }}</div></div></div>
            <div class="col-md-6"><div class="card p-4"><div class="card-title">Mercadería Total (Kg/Und)</div><div class="card-value text-primary">{{ cant_items }}</div></div></div>
            <div class="col-md-6"><div class="card p-4"><div class="card-title">Cuentas por Cobrar</div><div class="card-value text-danger">S/ {{ deuda }}</div></div></div>
            <div class="col-md-6"><div class="card p-4"><div class="card-title">Clientes Registrados</div><div class="card-value text-dark">{{ clientes }}</div></div></div>
        </div>
        {% endblock %}
        ''')

    # --- HTML NUEVO REGISTRO (CON PILLS ANIMADOS) ---
    with open('templates/nuevo.html', 'w', encoding='utf-8') as f:
        f.write('''
        {% extends "base.html" %}
        {% block titulo %}Añadir Nuevos Registros{% endblock %}
        {% block content %}
        <div class="card p-4">
            {% if msj %}<div class="alert alert-success">{{ msj }}</div>{% endif %}
            
            <!-- Usamos nav-pills en lugar de nav-tabs para el diseño de botones moderno -->
            <ul class="nav nav-pills" id="misTabs">
                <li class="nav-item"><a class="nav-link active" data-bs-toggle="pill" href="#cat">Categoría</a></li>
                <li class="nav-item"><a class="nav-link" data-bs-toggle="pill" href="#prod">Producto</a></li>
                <li class="nav-item"><a class="nav-link" data-bs-toggle="pill" href="#cli">Cliente</a></li>
                <li class="nav-item"><a class="nav-link" data-bs-toggle="pill" href="#flota">Flota</a></li>
                <li class="nav-item"><a class="nav-link" data-bs-toggle="pill" href="#trab">Trabajador</a></li>
            </ul>

            <div class="tab-content mt-4">
                <!-- Categoria (Se quita el class 'fade show' para que funcione la animacion CSS personalizada) -->
                <div class="tab-pane active" id="cat">
                    <form action="/guardar_cat" method="POST" class="w-50">
                        <label class="form-label fw-bold">Nombre Categoría</label><input type="text" name="nombre" class="form-control mb-3" required>
                        <button class="btn btn-primary">Guardar Categoría</button>
                    </form>
                </div>
                <!-- Producto -->
                <div class="tab-pane" id="prod">
                    <form action="/guardar_prod" method="POST" class="w-50">
                        <label class="form-label fw-bold">Categoría</label>
                        <select name="categoria" class="form-select mb-3">
                            {% for c in categorias %}<option value="{{ c }}">{{ c }}</option>{% endfor %}
                        </select>
                        <label class="form-label fw-bold">Nombre del Producto</label><input type="text" name="nombre" class="form-control mb-3" required>
                        <label class="form-label fw-bold">Cantidad / Kilos Iniciales</label><input type="number" name="cantidad" class="form-control mb-3" required>
                        <label class="form-label fw-bold">Precio Unitario (S/)</label><input type="number" step="0.01" name="precio" class="form-control mb-3" required>
                        <button class="btn btn-primary">Guardar Producto</button>
                    </form>
                </div>
                <!-- Cliente -->
                <div class="tab-pane" id="cli">
                    <form action="/guardar_cli" method="POST" class="w-50">
                        <label class="form-label fw-bold">Empresa</label><input type="text" name="emp" class="form-control mb-3" required>
                        <label class="form-label fw-bold">Representante</label><input type="text" name="rep" class="form-control mb-3" required>
                        <label class="form-label fw-bold">Ciudad</label><input type="text" name="ciu" class="form-control mb-3" required>
                        <button class="btn btn-primary">Guardar Cliente</button>
                    </form>
                </div>
                <!-- Flota -->
                <div class="tab-pane" id="flota">
                    <form action="/guardar_flota" method="POST" class="w-50">
                        <label class="form-label fw-bold">Tipo Vehículo</label>
                        <select name="tipo" class="form-select mb-3">
                            <option value="Mototaxi">Mototaxi</option><option value="Taxi">Taxi</option>
                            <option value="Motocarga">Motocarga</option><option value="Camión">Camión</option>
                        </select>
                        <label class="form-label fw-bold">Placa</label><input type="text" name="placa" class="form-control mb-3" required>
                        <label class="form-label fw-bold">Capacidad (Kg)</label><input type="number" step="0.1" name="capacidad" class="form-control mb-3" required>
                        <button class="btn btn-primary">Guardar Vehículo</button>
                    </form>
                </div>
                <!-- Trabajador -->
                <div class="tab-pane" id="trab">
                    <form action="/guardar_trabajador" method="POST" class="w-50">
                        <label class="form-label fw-bold">Nombre Completo</label><input type="text" name="nombre" class="form-control mb-3" required>
                        <label class="form-label fw-bold">Estatus</label>
                        <select name="estatus" class="form-select mb-3">
                            <option value="Activo">Activo</option><option value="Retirado">Retirado</option>
                        </select>
                        <label class="form-label fw-bold">Fecha Ingreso</label><input type="date" name="fecha" class="form-control mb-3" required>
                        <button class="btn btn-primary">Guardar Trabajador</button>
                    </form>
                </div>
            </div>
        </div>
        {% endblock %}
        ''')

    # --- HTML INVENTARIO ---
    with open('templates/inventario.html', 'w', encoding='utf-8') as f:
        f.write('''
        {% extends "base.html" %}
        {% block titulo %}Gestión de Inventario{% endblock %}
        {% block content %}
        <div class="table-wrapper">
            <table class="table table-hover text-center align-middle">
                <thead><tr><th>ID</th><th>Categoría</th><th>Producto</th><th>Stock Actual</th><th>Precio Unit.</th><th>Costo Total</th><th>Acción</th></tr></thead>
                <tbody>
                    {% for p in productos %}
                    <tr>
                        <td>{{ p[0] }}</td><td>{{ p[1] }}</td><td class="fw-bold">{{ p[2] }}</td><td>{{ p[3] }}</td>
                        <td>S/ {{ "%.2f"|format(p[4]) }}</td><td class="text-success fw-bold">S/ {{ "%.2f"|format(p[3]*p[4]) }}</td>
                        <td><button class="btn btn-danger btn-sm" onclick="abrirModal({{ p[0] }}, '{{ p[2] }}', {{ p[3] }}, {{ p[4] }})"><i class="fas fa-minus"></i> Sacar</button></td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>

        <div class="modal fade" id="modalSacar" tabindex="-1">
            <div class="modal-dialog modal-dialog-centered">
                <div class="modal-content p-3">
                    <div class="modal-header">
                        <h5 class="modal-title fw-bold fs-4" id="modal_nombre">Producto</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <form action="/sacar_mercaderia" method="POST">
                        <div class="modal-body text-center">
                            <p class="text-muted mb-4" id="modal_info"></p>
                            <input type="hidden" name="id_prod" id="modal_prod_id">
                            <label class="fw-bold mb-2">¿Cuántos Kilos/Unidades retirará?</label>
                            <input type="number" name="cantidad" id="modal_input_retirar" class="form-control form-control-lg text-center mx-auto mb-4" style="width: 200px;" required>
                            <div class="p-3 bg-light rounded text-start">
                                <div class="fs-5 mb-2 val-danger" id="lbl_val_ret">Valor a retirar: S/ 0.00</div>
                                <div class="fs-5 mb-2 val-primary" id="lbl_stk_res">Stock restante: --</div>
                                <div class="fs-5 val-success" id="lbl_val_res">Valor restante: S/ 0.00</div>
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button type="submit" class="btn btn-danger w-100 py-2 fs-5">Confirmar Retiro</button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
        {% endblock %}
        
        {% block scripts %}
        <script>
            let currentStock = 0; let currentPrecio = 0;
            function abrirModal(id, nombre, stock, precio) {
                document.getElementById('modal_prod_id').value = id;
                document.getElementById('modal_nombre').innerText = `Sacar: ${nombre}`;
                document.getElementById('modal_info').innerText = `Stock Actual: ${stock} | Precio: S/ ${precio.toFixed(2)}`;
                document.getElementById('modal_input_retirar').value = '';
                currentStock = stock; currentPrecio = precio;
                calcularValores();
                new bootstrap.Modal(document.getElementById('modalSacar')).show();
            }
            document.getElementById('modal_input_retirar').addEventListener('input', calcularValores);
            function calcularValores() {
                let ret = parseInt(document.getElementById('modal_input_retirar').value) || 0;
                if(ret > currentStock) {
                    document.getElementById('lbl_val_ret').innerText = "¡Error: Supera el stock actual!";
                    return;
                }
                let valRetirar = ret * currentPrecio;
                let stockRes = currentStock - ret;
                let valRes = stockRes * currentPrecio;
                document.getElementById('lbl_val_ret').innerText = `Valor a retirar: S/ ${valRetirar.toFixed(2)}`;
                document.getElementById('lbl_stk_res').innerText = `Stock restante: ${stockRes}`;
                document.getElementById('lbl_val_res').innerText = `Valor restante: S/ ${valRes.toFixed(2)}`;
            }
        </script>
        {% endblock %}
        ''')

    # --- HTML TABLAS SIMPLES ---
    with open('templates/tabla.html', 'w', encoding='utf-8') as f:
        f.write('''
        {% extends "base.html" %}
        {% block titulo %}{{ titulo }}{% endblock %}
        {% block content %}
        <div class="table-wrapper">
            <table class="table table-hover text-center align-middle">
                <thead><tr>{% for col in columnas %}<th>{{ col }}</th>{% endfor %}</tr></thead>
                <tbody>
                    {% for row in filas %}<tr>{% for cell in row %}<td>{{ cell }}</td>{% endfor %}</tr>{% endfor %}
                </tbody>
            </table>
        </div>
        {% endblock %}
        ''')

# ==========================================
# 2. BASE DE DATOS LÓGICA
# ==========================================
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS categorias (id INTEGER PRIMARY KEY, user_id INTEGER, nombre TEXT UNIQUE)''')
    c.execute('''CREATE TABLE IF NOT EXISTS clientes (id INTEGER PRIMARY KEY, user_id INTEGER, empresa TEXT, representante TEXT, ciudad TEXT, deuda REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS productos (id INTEGER PRIMARY KEY, user_id INTEGER, categoria TEXT, nombre TEXT, cantidad INTEGER, precio_unitario REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS historial (id INTEGER PRIMARY KEY, user_id INTEGER, tipo TEXT, producto TEXT, cantidad INTEGER, valor REAL, fecha TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS movilidad (id INTEGER PRIMARY KEY, user_id INTEGER, tipo TEXT, placa TEXT, capacidad_kg REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS trabajadores (id INTEGER PRIMARY KEY, user_id INTEGER, nombre TEXT, estatus TEXT, fecha_ingreso TEXT)''')
    
    c.execute("SELECT * FROM usuarios WHERE username='MVENANCIO'")
    if not c.fetchone():
        c.execute("INSERT INTO usuarios (username, password) VALUES ('MVENANCIO', '1234')")
        uid = c.lastrowid
        c.execute("INSERT INTO categorias (user_id, nombre) VALUES (?,?)", (uid, 'Granos'))
        c.execute("INSERT INTO productos (user_id, categoria, nombre, cantidad, precio_unitario) VALUES (?,?,?,?,?)", (uid, 'Granos', 'Café', 100, 20.0))
    conn.commit()
    conn.close()

def get_db(): return sqlite3.connect(DB_NAME)

# ==========================================
# 3. RUTAS FLASK (BACKEND)
# ==========================================
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        conn = get_db()
        res = conn.execute("SELECT id, username FROM usuarios WHERE username=? AND password=?", (request.form['username'], request.form['password'])).fetchone()
        if res:
            session['user_id'], session['username'] = res[0], res[1]
            return redirect(url_for('index'))
        return render_template('login.html', error="Credenciales incorrectas")
    return render_template('login.html')

@app.route('/logout')
def logout(): session.clear(); return redirect(url_for('login'))

@app.route('/index')
def index():
    if 'user_id' not in session: return redirect(url_for('login'))
    uid = session['user_id']
    conn = get_db()
    val_inv = conn.execute("SELECT SUM(cantidad * precio_unitario) FROM productos WHERE user_id=?", (uid,)).fetchone()[0] or 0
    cant_items = conn.execute("SELECT SUM(cantidad) FROM productos WHERE user_id=?", (uid,)).fetchone()[0] or 0
    deuda = conn.execute("SELECT SUM(deuda) FROM clientes WHERE user_id=?", (uid,)).fetchone()[0] or 0
    clientes = conn.execute("SELECT COUNT(*) FROM clientes WHERE user_id=?", (uid,)).fetchone()[0] or 0
    return render_template('index.html', val_inv=f"{val_inv:,.2f}", cant_items=cant_items, deuda=f"{deuda:,.2f}", clientes=clientes)

@app.route('/nuevo')
def nuevo():
    if 'user_id' not in session: return redirect(url_for('login'))
    cats = [row[0] for row in get_db().execute("SELECT nombre FROM categorias WHERE user_id=?", (session['user_id'],)).fetchall()]
    return render_template('nuevo.html', categorias=cats, msj=request.args.get('msj'))

@app.route('/guardar_cat', methods=['POST'])
def guardar_cat():
    conn = get_db()
    try:
        conn.execute("INSERT INTO categorias (user_id, nombre) VALUES (?,?)", (session['user_id'], request.form['nombre']))
        conn.commit()
    except: pass
    return redirect(url_for('nuevo', msj='Categoría Guardada'))

@app.route('/guardar_prod', methods=['POST'])
def guardar_prod():
    f = request.form
    conn = get_db()
    conn.execute("INSERT INTO productos (user_id, categoria, nombre, cantidad, precio_unitario) VALUES (?,?,?,?,?)", 
                 (session['user_id'], f['categoria'], f['nombre'], int(f['cantidad']), float(f['precio'])))
    conn.execute("INSERT INTO historial (user_id, tipo, producto, cantidad, valor, fecha) VALUES (?,?,?,?,?,?)",
                 (session['user_id'], 'ENTRADA', f['nombre'], f['cantidad'], float(f['precio'])*int(f['cantidad']), datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    return redirect(url_for('nuevo', msj='Producto Guardado'))

@app.route('/guardar_cli', methods=['POST'])
def guardar_cli():
    f = request.form
    conn = get_db()
    conn.execute("INSERT INTO clientes (user_id, empresa, representante, ciudad, deuda) VALUES (?,?,?,?,0)", 
                 (session['user_id'], f['emp'], f['rep'], f['ciu']))
    conn.commit()
    return redirect(url_for('nuevo', msj='Cliente Guardado'))

@app.route('/guardar_flota', methods=['POST'])
def guardar_flota():
    f = request.form
    conn = get_db()
    conn.execute("INSERT INTO movilidad (user_id, tipo, placa, capacidad_kg) VALUES (?,?,?,?)", 
                 (session['user_id'], f['tipo'], f['placa'], f['capacidad']))
    conn.commit()
    return redirect(url_for('nuevo', msj='Vehículo guardado en Flota'))

@app.route('/guardar_trabajador', methods=['POST'])
def guardar_trabajador():
    f = request.form
    conn = get_db()
    conn.execute("INSERT INTO trabajadores (user_id, nombre, estatus, fecha_ingreso) VALUES (?,?,?,?)", 
                 (session['user_id'], f['nombre'], f['estatus'], f['fecha']))
    conn.commit()
    return redirect(url_for('nuevo', msj='Trabajador Guardado'))

@app.route('/inventario')
def inventario():
    if 'user_id' not in session: return redirect(url_for('login'))
    prods = get_db().execute("SELECT id, categoria, nombre, cantidad, precio_unitario FROM productos WHERE user_id=?", (session['user_id'],)).fetchall()
    return render_template('inventario.html', productos=prods)

@app.route('/sacar_mercaderia', methods=['POST'])
def sacar_mercaderia():
    id_prod = request.form['id_prod']
    retirar = int(request.form['cantidad'])
    conn = get_db()
    prod = conn.execute("SELECT nombre, cantidad, precio_unitario FROM productos WHERE id=?", (id_prod,)).fetchone()
    if prod and retirar <= prod[1]:
        nuevo_stk = prod[1] - retirar
        conn.execute("UPDATE productos SET cantidad=? WHERE id=?", (nuevo_stk, id_prod))
        conn.execute("INSERT INTO historial (user_id, tipo, producto, cantidad, valor, fecha) VALUES (?,?,?,?,?,?)",
                     (session['user_id'], 'SALIDA', prod[0], retirar, retirar * prod[2], datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit()
    return redirect(url_for('inventario'))

@app.route('/historial')
def historial():
    if 'user_id' not in session: return redirect(url_for('login'))
    filas = get_db().execute("SELECT fecha, tipo, producto, cantidad, 'S/ ' || valor FROM historial WHERE user_id=? ORDER BY id DESC", (session['user_id'],)).fetchall()
    return render_template('tabla.html', titulo="Historial Movimientos", columnas=['Fecha', 'Tipo', 'Producto', 'Cantidad', 'Impacto'], filas=filas)

@app.route('/clientes')
def clientes():
    if 'user_id' not in session: return redirect(url_for('login'))
    filas = get_db().execute("SELECT empresa, representante, ciudad, 'S/ ' || deuda FROM clientes WHERE user_id=?", (session['user_id'],)).fetchall()
    return render_template('tabla.html', titulo="Directorio Clientes", columnas=['Empresa', 'Representante', 'Ciudad', 'Deuda'], filas=filas)

@app.route('/flota')
def flota():
    if 'user_id' not in session: return redirect(url_for('login'))
    filas = get_db().execute("SELECT tipo, placa, capacidad_kg FROM movilidad WHERE user_id=?", (session['user_id'],)).fetchall()
    return render_template('tabla.html', titulo="Directorio de Flota Movilidad", columnas=['Tipo de Vehículo', 'Placa', 'Capacidad (Kilos)'], filas=filas)

@app.route('/trabajadores')
def trabajadores():
    if 'user_id' not in session: return redirect(url_for('login'))
    filas = get_db().execute("SELECT nombre, estatus, fecha_ingreso FROM trabajadores WHERE user_id=?", (session['user_id'],)).fetchall()
    return render_template('tabla.html', titulo="Directorio de Personal", columnas=['Nombre Completo', 'Estatus', 'Fecha Ingreso'], filas=filas)

if __name__ == '__main__':
    crear_entorno_web()
    init_db()
    app.run(debug=True)