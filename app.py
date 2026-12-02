from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
from pathlib import Path

app = Flask(__name__)
DB = Path(__file__).with_name('happenly.db')

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con=db(); cur=con.cursor()
    cur.executescript('''
    CREATE TABLE IF NOT EXISTS plans(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,category TEXT,location TEXT,plan_date TEXT,budget TEXT,spots INTEGER,description TEXT,joined INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS someday(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,category TEXT DEFAULT 'Experience',done INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS journal(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,memory TEXT,completed TEXT,category TEXT);
    ''')
    if cur.execute('SELECT COUNT(*) FROM plans').fetchone()[0] == 0:
        cur.executemany('INSERT INTO plans(title,category,location,plan_date,budget,spots,description) VALUES(?,?,?,?,?,?,?)',[
          ('Pottery & Coffee Sunday','Art','Rajpur Road','Sunday, 11:00 AM','₹650',4,'Try wheel pottery, meet new people and finish with coffee.'),
          ('Sunrise Hike','Adventure','Mussoorie Road','Saturday, 5:30 AM','₹200',6,'A relaxed sunrise hike for people who want to start the weekend outside.'),
          ('Café Sketch Meetup','Social','Dehradun','Friday, 5:00 PM','₹350',5,'Bring a notebook, sketch casually and meet creative people.'),
          ('Learn to Bake Brownies','Learning','Dehradun','Sunday, 3:00 PM','₹500',3,'A beginner-friendly baking session with a small group.')])
    if cur.execute('SELECT COUNT(*) FROM someday').fetchone()[0] == 0:
        cur.executemany('INSERT INTO someday(title,category) VALUES(?,?)', [('Watch a sunrise','Adventure'),('Learn pottery','Art'),('Go on a solo date','Lifestyle')])
    con.commit(); con.close()

@app.route('/')
def home():
    con=db(); plans=con.execute('SELECT * FROM plans ORDER BY id DESC LIMIT 4').fetchall(); con.close()
    return render_template('index.html', plans=plans)

@app.route('/discover')
def discover():
    q=request.args.get('q','').strip(); category=request.args.get('category','')
    con=db(); sql='SELECT * FROM plans WHERE 1=1'; args=[]
    if q: sql+=' AND (title LIKE ? OR location LIKE ? OR description LIKE ?)'; args += [f'%{q}%']*3
    if category: sql+=' AND category=?'; args.append(category)
    plans=con.execute(sql+' ORDER BY id DESC',args).fetchall(); con.close()
    return render_template('discover.html', plans=plans, q=q, category=category)

@app.route('/create', methods=['GET','POST'])
def create():
    if request.method=='POST':
        f=request.form; con=db(); con.execute('INSERT INTO plans(title,category,location,plan_date,budget,spots,description) VALUES(?,?,?,?,?,?,?)',(f['title'],f['category'],f['location'],f['date'],f['budget'],int(f['spots']),f['description'])); con.commit(); con.close(); return redirect(url_for('discover'))
    return render_template('create.html')

@app.post('/join/<int:pid>')
def join(pid):
    con=db(); con.execute('UPDATE plans SET joined = CASE joined WHEN 1 THEN 0 ELSE 1 END WHERE id=?',(pid,)); con.commit(); con.close(); return redirect(request.referrer or url_for('discover'))

@app.route('/someday', methods=['GET','POST'])
def someday():
    con=db()
    if request.method=='POST':
        title=request.form['title'].strip()
        if title: con.execute('INSERT INTO someday(title,category) VALUES(?,?)',(title,request.form.get('category','Experience'))); con.commit()
    items=con.execute('SELECT * FROM someday WHERE done=0 ORDER BY id DESC').fetchall(); con.close(); return render_template('someday.html',items=items)

@app.post('/complete/<int:sid>')
def complete(sid):
    con=db(); item=con.execute('SELECT * FROM someday WHERE id=?',(sid,)).fetchone()
    if item:
        con.execute('UPDATE someday SET done=1 WHERE id=?',(sid,)); con.execute("INSERT INTO journal(title,memory,completed,category) VALUES(?,?,date('now'),?)",(item['title'],'I finally turned this someday into a memory.',item['category'])); con.commit()
    con.close(); return redirect(url_for('journal'))

@app.route('/journal')
def journal():
    con=db(); items=con.execute('SELECT * FROM journal ORDER BY id DESC').fetchall(); con.close(); return render_template('journal.html',items=items)

if __name__ == '__main__':
    init_db(); app.run(debug=True)
