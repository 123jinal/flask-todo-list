from flask import Flask,url_for,redirect,render_template,request,session,flash
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash ,check_password_hash
from dotenv import load_dotenv
import os
import re

load_dotenv()

app = Flask(__name__)
app.secret_key=os.getenv("SECRET_KEY")


# database connection
app.config['MYSQL_HOST']=os.getenv('DB_HOST')
app.config['MYSQL_USER']=os.getenv('DB_USER')
app.config['MYSQL_DB']=os.getenv('DB_NAME')
app.config['MYSQL_PASSWORD']=os.getenv('DB_PASSWORD')

mysql =MySQL(app)


@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register',methods =['GET','POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email=request.form['email'].lower()
        password=request.form['password'] 
        
        if not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            flash("invalid email")
            return redirect(url_for('register'))
        
        hashed_pw =generate_password_hash(password ,method='pbkdf2:sha256', salt_length=4)
        
        cur =mysql.connection.cursor()
        cur.execute("INSERT INTO users (name,email,password) VALUES (%s,%s,%s)",(name,email,hashed_pw))
        mysql.connection.commit()
        flash("Registrated successfully ")
        return redirect(url_for('login'))
           
    return render_template('register.html')

@app.route('/login',methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].lower()
        password= request.form['password']
        
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s",(email,))
        user =cur.fetchone()
        
        if user :
            stored_hash =user[3]
            if check_password_hash(stored_hash,password):
                session['user_id'] =user[0]
                session['name']=user[1] 
                return redirect(url_for('dashboard'))
            else:
                flash("wrong password")
        else:
            flash("Email not found") 
    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM tasks WHERE user_id = %s",(session['user_id'],))
    tasks =cur.fetchall()
    
    return render_template('dashboard.html',tasks =tasks)


@app.route('/add',methods=['GET','POST'])
def add():
    if request.method == 'POST':
        
        task_name = request.form['task_name']
        status =request.form['status']
        
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO  tasks (user_id, task_name,status) VALUES(%s,%s,%s)",(session['user_id'],task_name,status))
        mysql.connection.commit()
        flash("Task added")
        return redirect(url_for('dashboard'))
    return render_template('add_task.html')


@app.route('/edit/<int:id>',methods=['GET','POST'])
def edit(id):
    cur = mysql.connection.cursor()

    if request.method == 'POST':
        tname = request.form['task_name']
        status =request.form['status']
        cur.execute("UPDATE tasks SET task_name=%s, status=%s WHERE id=%s AND user_id=%s",(tname, status, id, session['user_id']))
        mysql.connection.commit()
        return redirect(url_for('dashboard'))
    
    cur.execute("SELECT * FROM tasks WHERE id=%s ",(id,))
    task=cur.fetchone()
    return render_template('edit_task.html',task=task)

@app.route('/delete/<int:id>')
def delete(id):
    cur =mysql.connection.cursor()
    cur.execute("DELETE FROM tasks WHERE id=%s",(id,))
    mysql.connection.commit()
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
   
if __name__ =="__main__":
    app.run(debug=True)
    
    

