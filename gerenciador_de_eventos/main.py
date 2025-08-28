from flask import render_template, redirect, url_for, flash, session, request
from functools import wraps
from config import app, db
from models import User, Evento
from forms import RegisterForm, LoginForm, FormularioEvento


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Você precisa estar logado para acessar esta página.', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    formulario = RegisterForm()

    print('Método:', request.method, 'Validação:', formulario.validate_on_submit())
    
    if formulario.validate_on_submit():
        usu = formulario.username.data
        sen = formulario.password.data
        print(f'-- {usu} -- {sen}')

        usu_ex = User.query.filter_by(username=usu).first()

        if usu_ex:
            print('Usuario ja existe')
        else:
            novo_usuario = User(username=usu, password=sen)
            db.session.add(novo_usuario)
            db.session.commit()
            print('Usuario Criado')
            return redirect(url_for('login'))

    return render_template('register.html', form=formulario)


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        usu = form.username.data
        sen = form.password.data
        user = User.query.filter_by(username=usu).first()
        if user and user.password == sen:
            session['user_id'] = user.id
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Usuário ou senha inválidos.', 'danger')

    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    session.pop('user_id', None)
    flash('Logout realizado com sucesso!', 'info')
    return redirect(url_for('login'))


@app.route('/dashboard/')
@login_required
def dashboard():
    todos_eventos = Evento.query.all()

    user_id = session.get('user_id')
    meus_eventos = Evento.query.filter_by(id_usuario=user_id).all()
    return render_template('dashboard.html', todos_eventos=todos_eventos, meus_eventos=meus_eventos, user_id=None)

@app.route('/dashboard/<int:user_id>')
@login_required
def dashboard_perfil(user_id):
    eventos_perfil = Evento.query.filter_by(id_usuario=user_id).all()
    return render_template('dashboard.html', meus_eventos=eventos_perfil, user_id=user_id)


@app.route('/create_event', methods=['GET', 'POST'])
@login_required
def create_event():
    formEvento = FormularioEvento()

    if formEvento.validate_on_submit():
        nome = formEvento.nome.data
        desc = formEvento.descricao.data
        dat = formEvento.data.data
        user_id = session.get('user_id')

        novoEvento = Evento(
            nome=nome,
            descricao=desc,
            dataEvento=dat,
            id_usuario=user_id
        )
        db.session.add(novoEvento)
        db.session.commit()

        flash('Evento criado com sucesso!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('create_event.html', form=formEvento)


@app.route('/edit_event/<int:event_id>', methods=['GET', 'POST'])
@login_required
def edit_event(event_id):
    evento = Evento.query.get_or_404(event_id)

    if evento.id_usuario != session.get('user_id'):
        flash('Você não tem permissão para editar este evento.', 'danger')
        return redirect(url_for('dashboard'))

    form = FormularioEvento(obj=evento)  

    if form.validate_on_submit():
        evento.nome = form.nome.data
        evento.descricao = form.descricao.data
        evento.dataEvento = form.data.data
        db.session.commit()
        flash('Evento atualizado com sucesso!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('edit_event.html', form=form, evento=evento)


@app.route('/delete_event/<int:event_id>', methods=['POST'])
@login_required
def delete_event(event_id):
    evento = Evento.query.get_or_404(event_id)

    if evento.id_usuario != session.get('user_id'):
        flash('Você não tem permissão para apagar este evento.', 'danger')
        return redirect(url_for('dashboard'))

    db.session.delete(evento)
    db.session.commit()
    flash('Evento removido com sucesso!', 'info')
    return redirect(url_for('dashboard'))


if __name__ == '__main__':
    app.run(debug=True)
