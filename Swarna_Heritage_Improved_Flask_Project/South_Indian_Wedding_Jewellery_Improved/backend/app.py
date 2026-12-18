from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'jewellery.db')
app = Flask(__name__, template_folder='../frontend/templates', static_folder='static')
app.secret_key = 'replace-this-with-a-long-random-secret-before-deployment'

PRODUCTS = [
 {'id':1,'name':'Lakshmi Temple Haram','category':'Necklaces','price':78500,'image':'lakshmi-temple-haram.jpg','tag':'Bestseller','desc':'A statement temple haram with a Lakshmi motif, fine antique finish and traditional South Indian detailing.'},
 {'id':2,'name':'Antique Gold Jhumkas','category':'Earrings','price':18500,'image':'antique-gold-jhumkas.jpg','tag':'Handcrafted','desc':'Classic dome jhumkas with ruby accents, delicate filigree and tiny gold bead drops.'},
 {'id':3,'name':'Kasu Mala Necklace','category':'Necklaces','price':62500,'image':'kasu-mala-necklace.jpg','tag':'Heritage edit','desc':'A timeless coin necklace inspired by heirloom South Indian bridal jewellery.'},
 {'id':4,'name':'Temple Gold Bangles','category':'Bangles','price':32900,'image':'temple-gold-bangles.jpg','tag':'Limited edit','desc':'A pair of ornate temple bangles with traditional motifs and detailed craftsmanship.'},
 {'id':5,'name':'Bridal Temple Jewellery Set','category':'Bridal Sets','price':112000,'image':'bridal-necklace-set.jpg','tag':'Bridal favourite','desc':'A coordinated necklace and earring set designed for a memorable bridal look.'},
 {'id':6,'name':'Ruby Temple Ring','category':'Rings','price':12900,'image':'ruby-temple-ring.jpg','tag':'New arrival','desc':'A bold temple-inspired ring featuring a ruby-coloured centre stone and intricate gold work.'},
 {'id':7,'name':'Traditional Gold Anklets','category':'Anklets','price':24500,'image':'gold-anklets.jpg','tag':'Classic','desc':'Graceful traditional anklets with delicate bead details and a warm gold finish.'},
 {'id':8,'name':'Lakshmi Gold Maang Tikka','category':'Pendants','price':15900,'image':'lakshmi-maang-tikka.jpg','tag':'Festive pick','desc':'A statement forehead ornament with a Lakshmi-inspired pendant and stone accents.'},
]

def db():
    con=sqlite3.connect(DB_PATH); con.row_factory=sqlite3.Row; return con

def init_db():
    with db() as con:
        con.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password TEXT NOT NULL)')
        con.execute('CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, items TEXT NOT NULL, total INTEGER NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)')

def current_user():
    if 'user_id' not in session: return None
    with db() as con: return con.execute('SELECT id,name,email FROM users WHERE id=?',(session['user_id'],)).fetchone()

def get_product(pid): return next((p for p in PRODUCTS if p['id']==pid), None)
def cart_items():
    cart=session.get('cart',{})
    result=[]
    for key,qty in cart.items():
        p=get_product(int(key))
        if p:
            item=p.copy(); item['qty']=int(qty); item['subtotal']=item['price']*item['qty']; result.append(item)
    return result

@app.context_processor
def inject_globals():
    cart=session.get('cart',{})
    return {'nav_user':current_user(),'cart_count':sum(int(x) for x in cart.values()),'wishlist_count':len(session.get('wishlist',[]))}

@app.route('/')
def home(): return render_template('home.html', products=PRODUCTS[:4])

@app.route('/explore')
def explore():
    category=request.args.get('category','All')
    products=PRODUCTS if category=='All' else [p for p in PRODUCTS if p['category']==category]
    return render_template('explore.html',products=products,category=category,categories=['All','Necklaces','Earrings','Bangles','Pendants','Bridal Sets','Rings','Anklets'])

@app.route('/product/<int:pid>')
def product(pid):
    p=get_product(pid)
    if not p: return redirect(url_for('explore'))
    return render_template('product.html',p=p)

@app.route('/wishlist')
def wishlist():
    saved=[get_product(int(i)) for i in session.get('wishlist',[])]; return render_template('wishlist.html',products=[p for p in saved if p])

@app.route('/wishlist/toggle/<int:pid>',methods=['POST'])
def toggle_wishlist(pid):
    if not get_product(pid): return redirect(url_for('explore'))
    saved=session.get('wishlist',[]); key=str(pid)
    if key in saved: saved.remove(key); flash('Removed from your wishlist.')
    else: saved.append(key); flash('Added to your wishlist.')
    session['wishlist']=saved; return redirect(request.referrer or url_for('explore'))

@app.route('/buy-now/<int:pid>',methods=['POST'])
def buy_now(pid):
    if not get_product(pid): return redirect(url_for('explore'))
    cart=session.get('cart',{}); cart[str(pid)]=int(request.form.get('quantity',1)); session['cart']=cart
    return redirect(url_for('checkout'))

@app.route('/cart')
def cart():
    items=cart_items(); return render_template('cart.html',items=items,total=sum(i['subtotal'] for i in items))

@app.route('/cart/add/<int:pid>',methods=['POST'])
def add_cart(pid):
    if not get_product(pid): return redirect(url_for('explore'))
    cart=session.get('cart',{}); key=str(pid); cart[key]=int(cart.get(key,0))+int(request.form.get('quantity',1)); session['cart']=cart
    flash('Added to your bag.'); return redirect(request.referrer or url_for('cart'))

@app.route('/cart/update',methods=['POST'])
def update_cart():
    cart=session.get('cart',{})
    for key,value in request.form.items():
        if key.startswith('qty_'):
            pid=key[4:]
            try: qty=max(0,min(10,int(value)))
            except ValueError: qty=1
            if qty==0: cart.pop(pid,None)
            else: cart[pid]=qty
    session['cart']=cart; flash('Your bag has been updated.'); return redirect(url_for('cart'))

@app.route('/checkout',methods=['GET','POST'])
def checkout():
    items=cart_items()
    if not items: flash('Your bag is empty.'); return redirect(url_for('explore'))
    if request.method=='POST':
        user=current_user()
        if not user: flash('Please sign in before placing your order.'); return redirect(url_for('login',next=url_for('checkout')))
        total=sum(i['subtotal'] for i in items)
        summary='; '.join(f"{i['name']} x{i['qty']}" for i in items)
        with db() as con: con.execute('INSERT INTO orders(user_id,items,total) VALUES(?,?,?)',(user['id'],summary,total))
        session['cart']={}; flash('Your demo order has been placed successfully. No payment was collected.'); return redirect(url_for('orders'))
    return render_template('checkout.html',items=items,total=sum(i['subtotal'] for i in items))

@app.route('/orders')
def orders():
    user=current_user()
    if not user: return redirect(url_for('login'))
    with db() as con: rows=con.execute('SELECT * FROM orders WHERE user_id=? ORDER BY id DESC',(user['id'],)).fetchall()
    return render_template('orders.html',orders=rows)

@app.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        if not name or not email or len(password)<6: flash('Enter your name, a valid email and a password with at least 6 characters.'); return redirect(url_for('register'))
        try:
            with db() as con: cur=con.execute('INSERT INTO users(name,email,password) VALUES(?,?,?)',(name,email,generate_password_hash(password))); session['user_id']=cur.lastrowid
            flash('Welcome to Swarna Heritage!'); return redirect(url_for('home'))
        except sqlite3.IntegrityError: flash('That email is already registered. Please sign in.')
    return render_template('auth.html',mode='Create account')

@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        with db() as con: user=con.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
        if user and check_password_hash(user['password'],password):
            session['user_id']=user['id']; flash('You are signed in.'); return redirect(request.args.get('next') or url_for('home'))
        flash('Email or password is incorrect.')
    return render_template('auth.html',mode='Sign in')

@app.route('/logout')
def logout(): session.clear(); flash('You have been signed out.'); return redirect(url_for('home'))

if __name__=='__main__':
    init_db(); app.run(debug=True)
