from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float

app = Flask(__name__)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# configure the SQLite database, relative to the app instance folder
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///books_collection.db"
# initialize the app with the extension
db.init_app(app)

class Book(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(250), nullable=False, unique=True)
    author: Mapped[str] = mapped_column(String(250), nullable=False)
    rating: Mapped[float] = mapped_column(Float, nullable=False)


@app.route('/')
def home():
    db.create_all()
    db_books = db.session.execute(db.select(Book)).scalars().all()
    return render_template('index.html', books=db_books)


@app.route("/add", methods=['POST', 'GET'])
def add():
    if request.method == 'POST':
        name = request.form['book_name']
        author = request.form['book_author']
        rating = request.form['book_rating']

        new_book = Book(title=name, author=author, rating=rating)
        db.session.add(new_book)
        db.session.commit()

        return redirect(url_for('home'))
    else:
        return render_template('add.html')


@app.route("/edit/<int:book_id>", methods=['GET', 'POST'])
def edit(book_id):
    book = db.session.execute(db.select(Book).where(Book.id == book_id)).scalars().first()
    print(book)
    if request.method == 'POST':
        book.rating = request.form['book_rating']
        db.session.commit()
        return redirect(url_for('home'))
    return render_template("edit.html", book = book)


@app.route("/delete/<int:book_id>")
def delete(book_id):
    book = db.session.execute(db.select(Book).where(Book.id == book_id)).scalars().first()
    db.session.delete(book)
    db.session.commit()
    return redirect(url_for('home'))


if __name__ == "__main__":
    app.run(debug=True)

