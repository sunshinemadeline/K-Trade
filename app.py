from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "secretkey"  # For session management

# --- DATABASE SETUP ---
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY,
                    username TEXT UNIQUE,
                    password TEXT)''')
    
    # Photocards master table
    c.execute('''CREATE TABLE IF NOT EXISTS photocards (
                id INTEGER PRIMARY KEY,
                group_name TEXT,
                member_name TEXT,
                album TEXT,
                card_type TEXT,
                image_url TEXT
            )''')
    
    # Users' cards
    c.execute('''CREATE TABLE IF NOT EXISTS usercards (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                photocard_id INTEGER,
                wanted_photocard_id INTEGER,
                FOREIGN KEY(user_id) REFERENCES users(id),
                FOREIGN KEY(photocard_id) REFERENCES photocards(id),
                FOREIGN KEY(wanted_photocard_id) REFERENCES photocards(id),
                UNIQUE(user_id, photocard_id, wanted_photocard_id)
            )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY,
                sender_id INTEGER,
                receiver_id INTEGER,
                trade_post_id INTEGER,
                body TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(sender_id) REFERENCES users(id),
                FOREIGN KEY(receiver_id) REFERENCES users(id),
                FOREIGN KEY(trade_post_id) REFERENCES usercards(id)
            )''')
    
    conn.commit()
    conn.close()

init_db()

# --- ROUTES ---
@app.route('/')
def index():
    return render_template("index.html")

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        try:
            c.execute(
                "INSERT INTO users (username, password) VALUES (?,?)",
                (username, password)
            )
            conn.commit()

            # get the new user's id
            user_id = c.lastrowid

            # log them in
            session['user_id'] = user_id
            session['username'] = username

            conn.close()

            return redirect('/')

        except sqlite3.IntegrityError:
            conn.close()
            return "Username already exists!"

    return render_template("register.html")

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        c.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = c.fetchone()
        conn.close()

        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect('/')
        else:
            return "Invalid login!"

    return render_template("login.html")

@app.route('/mycards', methods=['GET', 'POST'])
def mycards():
    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    # ADD NEW TRADE POST
    if request.method == 'POST':
        photocard_id = request.form['photocard_id']
        wanted_photocard_id = request.form['wanted_photocard_id']

        # prevent same card trade
        if photocard_id == wanted_photocard_id:
            conn.close()
            return redirect('/mycards?samecard=1')

        # prevent duplicate post
        c.execute("""
            SELECT id
            FROM usercards
            WHERE user_id = ?
              AND photocard_id = ?
              AND wanted_photocard_id = ?
        """, (session['user_id'], photocard_id, wanted_photocard_id))

        existing_post = c.fetchone()

        if existing_post:
            conn.close()
            return redirect('/mycards?duplicate=1')

        c.execute("""
            INSERT INTO usercards (user_id, photocard_id, wanted_photocard_id)
            VALUES (?, ?, ?)
        """, (session['user_id'], photocard_id, wanted_photocard_id))

        conn.commit()
        conn.close()

        return redirect('/mycards?added=1')

    # GET USER'S CURRENT TRADE POSTS
    c.execute("""
        SELECT
            uc.id,
            have.group_name, have.member_name, have.album, have.card_type, have.image_url,
            want.group_name, want.member_name, want.album, want.card_type, want.image_url
        FROM usercards uc
        JOIN photocards have ON uc.photocard_id = have.id
        JOIN photocards want ON uc.wanted_photocard_id = want.id
        WHERE uc.user_id = ?
        ORDER BY uc.id DESC
    """, (session['user_id'],))

    usercards = c.fetchall()

    # PRESELECTED CARD IDS FROM SEARCH/CARD DETAIL PAGE
    preselected_have = request.args.get('have_id', '')
    preselected_want = request.args.get('want_id', '')

    # FILTER VALUES FOR "I HAVE"
    have_group = request.args.get('have_group', '')
    have_member = request.args.get('have_member', '')
    have_album = request.args.get('have_album', '')

    # FILTER VALUES FOR "I WANT"
    want_group = request.args.get('want_group', '')
    want_member = request.args.get('want_member', '')
    want_album = request.args.get('want_album', '')

    # ---------- HAVE FILTER OPTIONS ----------

    c.execute("SELECT DISTINCT group_name FROM photocards ORDER BY group_name")
    have_groups = [row[0] for row in c.fetchall()]

    if have_group:
        c.execute("""
            SELECT DISTINCT member_name
            FROM photocards
            WHERE group_name = ?
            ORDER BY member_name
        """, (have_group,))
    else:
        c.execute("""
            SELECT DISTINCT member_name
            FROM photocards
            ORDER BY member_name
        """)
    have_members = [row[0] for row in c.fetchall()]

    have_album_query = """
        SELECT DISTINCT album
        FROM photocards
        WHERE 1=1
    """
    have_album_params = []

    if have_group:
        have_album_query += " AND group_name = ?"
        have_album_params.append(have_group)

    if have_member:
        have_album_query += " AND member_name = ?"
        have_album_params.append(have_member)

    have_album_query += " ORDER BY album"
    c.execute(have_album_query, have_album_params)
    have_albums = [row[0] for row in c.fetchall()]

    # ---------- WANT FILTER OPTIONS ----------

    c.execute("SELECT DISTINCT group_name FROM photocards ORDER BY group_name")
    want_groups = [row[0] for row in c.fetchall()]

    if want_group:
        c.execute("""
            SELECT DISTINCT member_name
            FROM photocards
            WHERE group_name = ?
            ORDER BY member_name
        """, (want_group,))
    else:
        c.execute("""
            SELECT DISTINCT member_name
            FROM photocards
            ORDER BY member_name
        """)
    want_members = [row[0] for row in c.fetchall()]

    want_album_query = """
        SELECT DISTINCT album
        FROM photocards
        WHERE 1=1
    """
    want_album_params = []

    if want_group:
        want_album_query += " AND group_name = ?"
        want_album_params.append(want_group)

    if want_member:
        want_album_query += " AND member_name = ?"
        want_album_params.append(want_member)

    want_album_query += " ORDER BY album"
    c.execute(want_album_query, want_album_params)
    want_albums = [row[0] for row in c.fetchall()]

    # ---------- FILTERED HAVE CARD DROPDOWN ----------

    have_query = """
        SELECT id, group_name, member_name, album, card_type, image_url
        FROM photocards
        WHERE 1=1
    """
    have_params = []

    if have_group:
        have_query += " AND group_name = ?"
        have_params.append(have_group)

    if have_member:
        have_query += " AND member_name = ?"
        have_params.append(have_member)

    if have_album:
        have_query += " AND album = ?"
        have_params.append(have_album)

    have_query += " ORDER BY group_name, member_name, album, card_type"
    c.execute(have_query, have_params)
    have_cards = c.fetchall()

    # ---------- FILTERED WANT CARD DROPDOWN ----------

    want_query = """
        SELECT id, group_name, member_name, album, card_type, image_url
        FROM photocards
        WHERE 1=1
    """
    want_params = []

    if want_group:
        want_query += " AND group_name = ?"
        want_params.append(want_group)

    if want_member:
        want_query += " AND member_name = ?"
        want_params.append(want_member)

    if want_album:
        want_query += " AND album = ?"
        want_params.append(want_album)

    want_query += " ORDER BY group_name, member_name, album, card_type"
    c.execute(want_query, want_params)
    want_cards = c.fetchall()

    conn.close()

    return render_template(
        "mycards.html",
        usercards=usercards,

        have_cards=have_cards,
        want_cards=want_cards,

        have_groups=have_groups,
        have_members=have_members,
        have_albums=have_albums,

        want_groups=want_groups,
        want_members=want_members,
        want_albums=want_albums,

        preselected_have=preselected_have,
        preselected_want=preselected_want,

        have_group=have_group,
        have_member=have_member,
        have_album=have_album,

        want_group=want_group,
        want_member=want_member,
        want_album=want_album
    )

@app.route('/delete_trade/<int:trade_id>', methods=['POST'])
def delete_trade(trade_id):
    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("""
        DELETE FROM usercards
        WHERE id = ? AND user_id = ?
    """, (trade_id, session['user_id']))

    conn.commit()
    conn.close()

    return redirect('/mycards')

@app.route('/search', methods=['GET'])
def search():
    group_name = request.args.get('group_name', '')
    member_name = request.args.get('member_name', '')
    album = request.args.get('album', '')
    card_type = request.args.get('card_type', '')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    # GROUPS: always show all groups
    c.execute("SELECT DISTINCT group_name FROM photocards ORDER BY group_name")
    groups = [row[0] for row in c.fetchall()]

    # MEMBERS: filter by selected group
    if group_name:
        c.execute("""
            SELECT DISTINCT member_name
            FROM photocards
            WHERE group_name = ?
            ORDER BY member_name
        """, (group_name,))
    else:
        c.execute("""
            SELECT DISTINCT member_name
            FROM photocards
            ORDER BY member_name
        """)
    members = [row[0] for row in c.fetchall()]

    # ALBUMS: filter by selected group/member
    album_query = "SELECT DISTINCT album FROM photocards WHERE 1=1"
    album_params = []

    if group_name:
        album_query += " AND group_name = ?"
        album_params.append(group_name)

    if member_name:
        album_query += " AND member_name = ?"
        album_params.append(member_name)

    album_query += " ORDER BY album"
    c.execute(album_query, album_params)
    albums = [row[0] for row in c.fetchall()]

    # CARD TYPES: filter by selected group/member/album
    type_query = "SELECT DISTINCT card_type FROM photocards WHERE 1=1"
    type_params = []

    if group_name:
        type_query += " AND group_name = ?"
        type_params.append(group_name)

    if member_name:
        type_query += " AND member_name = ?"
        type_params.append(member_name)

    if album:
        type_query += " AND album = ?"
        type_params.append(album)

    type_query += " ORDER BY card_type"
    c.execute(type_query, type_params)
    card_types = [row[0] for row in c.fetchall()]

    # RESULTS
    query = """
        SELECT id, group_name, member_name, album, card_type, image_url
        FROM photocards
        WHERE 1=1
    """
    params = []

    if group_name:
        query += " AND group_name = ?"
        params.append(group_name)

    if member_name:
        query += " AND member_name = ?"
        params.append(member_name)

    if album:
        query += " AND album = ?"
        params.append(album)

    if card_type:
        query += " AND card_type = ?"
        params.append(card_type)

    query += " ORDER BY group_name, member_name, album, card_type"

    c.execute(query, params)
    results = c.fetchall()

    conn.close()

    return render_template(
        "search.html",
        results=results,
        groups=groups,
        members=members,
        albums=albums,
        card_types=card_types,
        selected_group=group_name,
        selected_member=member_name,
        selected_album=album,
        selected_card_type=card_type
    )

@app.route('/matches')
def matches():
    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("""
        SELECT
            other_user.username,
            other_post.id,

            have_other.group_name, have_other.member_name, have_other.album, have_other.card_type, have_other.image_url,
            want_other.group_name, want_other.member_name, want_other.album, want_other.card_type, want_other.image_url,

            have_me.group_name, have_me.member_name, have_me.album, have_me.card_type, have_me.image_url,
            want_me.group_name, want_me.member_name, want_me.album, want_me.card_type, want_me.image_url

        FROM usercards my_post
        JOIN usercards other_post
          ON other_post.user_id != my_post.user_id
         AND other_post.photocard_id = my_post.wanted_photocard_id
         AND other_post.wanted_photocard_id = my_post.photocard_id

        JOIN users other_user ON other_post.user_id = other_user.id

        JOIN photocards have_other ON other_post.photocard_id = have_other.id
        JOIN photocards want_other ON other_post.wanted_photocard_id = want_other.id

        JOIN photocards have_me ON my_post.photocard_id = have_me.id
        JOIN photocards want_me ON my_post.wanted_photocard_id = want_me.id

        WHERE my_post.user_id = ?
        ORDER BY other_user.username
    """, (session['user_id'],))

    matches = c.fetchall()
    conn.close()
    return render_template("matches.html", matches=matches)

@app.route('/card/<int:card_id>')
def card_detail(card_id):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("""
        SELECT id, group_name, member_name, album, card_type, image_url
        FROM photocards
        WHERE id = ?
    """, (card_id,))
    card = c.fetchone()

    if not card:
        conn.close()
        return "Card not found"

    current_user_id = session.get('user_id')

    c.execute("""
        SELECT
            uc.id,
            u.username,
            want.group_name,
            want.member_name,
            want.album,
            want.card_type,
            want.image_url,

            CASE
                WHEN my_post.id IS NOT NULL THEN 1
                ELSE 0
            END AS is_exact_match
        FROM usercards uc
        JOIN users u ON uc.user_id = u.id
        JOIN photocards want ON uc.wanted_photocard_id = want.id

        LEFT JOIN usercards my_post
          ON my_post.user_id = ?
         AND my_post.photocard_id = uc.wanted_photocard_id
         AND my_post.wanted_photocard_id = uc.photocard_id

        WHERE uc.photocard_id = ?
        ORDER BY is_exact_match DESC, u.username
    """, (current_user_id, card_id))

    posts = c.fetchall()
    conn.close()

    return render_template("card_detail.html", card=card, posts=posts)

@app.route('/message/<int:trade_id>', methods=['GET', 'POST'])
def message_user(trade_id):
    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("""
        SELECT uc.id, uc.user_id, u.username,
               have.group_name, have.member_name, have.album, have.card_type
        FROM usercards uc
        JOIN users u ON uc.user_id = u.id
        JOIN photocards have ON uc.photocard_id = have.id
        WHERE uc.id = ?
    """, (trade_id,))
    trade = c.fetchone()

    if not trade:
        conn.close()
        return "Trade post not found"

    receiver_id = trade[1]

    if receiver_id == session['user_id']:
        conn.close()
        return redirect('/mycards')

    if request.method == 'POST':
        body = request.form['body']

        c.execute("""
            INSERT INTO messages (sender_id, receiver_id, trade_post_id, body)
            VALUES (?, ?, ?, ?)
        """, (session['user_id'], receiver_id, trade_id, body))

        conn.commit()
        conn.close()

        return redirect('/inbox?sent=1')

    conn.close()
    return render_template("message_user.html", trade=trade)

@app.route('/inbox')
def inbox():
    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("""
        SELECT
            m.id,
            sender.username,
            sender.id,
            m.body,
            m.created_at,
            have.group_name,
            have.member_name,
            have.album,
            have.card_type
        FROM messages m
        JOIN users sender ON m.sender_id = sender.id
        LEFT JOIN usercards uc ON m.trade_post_id = uc.id
        LEFT JOIN photocards have ON uc.photocard_id = have.id
        WHERE m.receiver_id = ?
        ORDER BY m.created_at DESC
    """, (session['user_id'],))

    messages = c.fetchall()
    conn.close()

    return render_template("inbox.html", messages=messages)

@app.route('/reply/<int:receiver_id>', methods=['GET', 'POST'])
def reply_user(receiver_id):
    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT id, username FROM users WHERE id = ?", (receiver_id,))
    receiver = c.fetchone()

    if not receiver:
        conn.close()
        return "User not found"

    if receiver_id == session['user_id']:
        conn.close()
        return redirect('/inbox')

    if request.method == 'POST':
        body = request.form['body']

        c.execute("""
            INSERT INTO messages (sender_id, receiver_id, trade_post_id, body)
            VALUES (?, ?, NULL, ?)
        """, (session['user_id'], receiver_id, body))

        conn.commit()
        conn.close()

        return redirect('/inbox?sent=1')

    conn.close()
    return render_template("reply_user.html", receiver=receiver)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)