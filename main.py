from datetime import date
from flask import Flask, abort, render_template, redirect, url_for, flash
from flask_bootstrap import Bootstrap5
from flask_ckeditor import CKEditor
from flask_gravatar import Gravatar
from flask_login import UserMixin, login_user, LoginManager, current_user, logout_user ,login_required
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import relationship, DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Text
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
import os
from  dotenv import load_dotenv
from forms import CreatePostForm
from forms import Register_form ,Login_form,CommentForm
load_dotenv()
'''
Make sure the required packages are installed: 
Open the Terminal in PyCharm (bottom left). 

On Windows type:
python -m pip install -r requirements.txt

On MacOS type:
pip3 install -r requirements.txt

This will install the packages from the requirements.txt for this project.
'''

app = Flask(__name__)

gravatar = Gravatar(app,
                    size=100,
                    rating='g',
                    default='retro',
                    force_default=False,
                    force_lower=False)

app.config['SECRET_KEY'] = os.environ["SECRET_KEY"]
ckeditor = CKEditor(app)
Bootstrap5(app)

# TODO: Configure Flask-Login


# CREATE DATABASE
class Base(DeclarativeBase):
    pass
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///posts.db"
db = SQLAlchemy(model_class=Base)
db.init_app(app)


class User(db.Model,UserMixin):
    id : Mapped[int] = mapped_column(Integer,primary_key=True)
    email : Mapped[str] = mapped_column(String,unique=True,nullable=True)
    password : Mapped[str] = mapped_column(String,nullable=True)
    name : Mapped[str] = mapped_column(String,nullable=True)
    posts = relationship("BlogPost", back_populates="author")
    comments = relationship("Comments", back_populates="comments_posted")


# CONFIGURE TABLES
class BlogPost(db.Model):
    __tablename__ = "blog_posts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    subtitle: Mapped[str] = mapped_column(String(250), nullable=False)
    date: Mapped[str] = mapped_column(String(250), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    #author_: Mapped[str] = mapped_column(String(250), nullable=False)
    img_url: Mapped[str] = mapped_column(String(250), nullable=False)
    author_id :Mapped[int] = mapped_column(Integer,db.ForeignKey("user.id"))
    author = relationship("User",back_populates="posts")
    comments_author = relationship("Comments",back_populates="parent_post")


class Comments(db.Model):
    id : Mapped[int] = mapped_column(Integer,primary_key=True)
    comments : Mapped[str] = mapped_column(Text,nullable=False)
    author_id : Mapped[int] = mapped_column(Integer,db.ForeignKey("user.id"))
    comments_posted = relationship("User",back_populates="comments")
    post_id: Mapped[int] = mapped_column(Integer, db.ForeignKey("blog_posts.id"))
    parent_post = relationship("BlogPost", back_populates="comments_author")


with app.app_context():
    db.create_all()

# TODO: Create a User table for all your registered users.

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return db.get_or_404(User,user_id)

# TODO: Use Werkzeug to hash the user's password when creating a new user.
@app.route('/register',methods=["POST","GET"])
def register():
    form = Register_form()
    if form.validate_on_submit():
        result = db.session.execute(db.select(User).where(User.email == form.email.data)).scalar()
        if result:
            flash("You've already signed up with that email, log in instead!")
            return redirect(url_for("login"))

        password_hash_salt = generate_password_hash(form.password.data,method='pbkdf2:sha256',salt_length=8)

        new_user = User(email=form.email.data,password=password_hash_salt,name=form.name.data)

        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for("get_all_posts"))
    return render_template("register.html",form=form)


# TODO: Retrieve a user from the database based on their email. 
@app.route('/login',methods=["POST","GET"])
def login():
    form = Login_form()
    if form.validate_on_submit():

        email = form.email.data
        password = form.password.data
        result = db.session.execute(db.select(User).where(User.email == email)).scalar()
        if result and check_password_hash(result.password,password):
            login_user(result)
            return redirect(url_for("get_all_posts"))
        elif not result:
            flash("Your Email does not exist")

        elif not check_password_hash(result.password,password):
            flash("Your password is wrong try again")
    return render_template("login.html",form=form)


@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('get_all_posts'))




#@login_required
@app.route('/')
def get_all_posts():
    result = db.session.execute(db.select(BlogPost))
    posts = result.scalars().all()
    return render_template("index.html", all_posts=posts)


# TODO: Allow logged-in users to comment on posts
@app.route("/post/<int:post_id>",methods=["GET","POST"])
def show_post(post_id):
    form = CommentForm()
    requested_post = db.get_or_404(BlogPost, post_id)
    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash("You need to login first")
            return redirect(url_for("login"))
        new_comment = Comments(comments=form.comment.data,author_id=current_user.id, post_id=post_id)
        db.session.add(new_comment)
        db.session.commit()
    return render_template("post.html", post=requested_post,form=form,comments=requested_post.comments_author)


# TODO: Use a decorator so only an admin user can create a new post
@app.route("/new-post", methods=["GET", "POST"])
def add_new_post():
    form = CreatePostForm()
    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash("You need to login first")
            return redirect(url_for("login"))
        new_post = BlogPost(
            title=form.title.data,
            subtitle=form.subtitle.data,
            body=form.body.data,
            img_url=form.img_url.data,
            author=current_user,
            date=date.today().strftime("%B %d, %Y")
        )
        db.session.add(new_post)
        db.session.commit()
        return redirect(url_for("get_all_posts"))
    return render_template("make-post.html", form=form)


# TODO: Use a decorator so only an admin user can edit a post

def admin_only(func):
    @wraps(func)
    def wrapper(*args,**kwargs):
        if not current_user.is_authenticated or current_user.id != 1:
            return abort(403)
        return func(*args,**kwargs)

    return wrapper


@app.route("/edit-post/<int:post_id>", methods=["GET", "POST"])
@admin_only
def edit_post(post_id):
    post = db.get_or_404(BlogPost, post_id)
    edit_form = CreatePostForm(
        title=post.title,
        subtitle=post.subtitle,
        img_url=post.img_url,
        author=post.author,
        body=post.body
    )
    if edit_form.validate_on_submit():
        post.title = edit_form.title.data
        post.subtitle = edit_form.subtitle.data
        post.img_url = edit_form.img_url.data
        post.author = current_user
        post.body = edit_form.body.data
        db.session.commit()
        return redirect(url_for("show_post", post_id=post.id))
    return render_template("make-post.html", form=edit_form, is_edit=True)


# TODO: Use a decorator so only an admin user can delete a post

@app.route("/delete/<int:post_id>")
@admin_only
def delete_post(post_id):
    post_to_delete = db.get_or_404(BlogPost, post_id)
    db.session.delete(post_to_delete)
    db.session.commit()
    return redirect(url_for('get_all_posts'))


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


if __name__ == "__main__":
    app.run(debug=False, port=5002)
