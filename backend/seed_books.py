import asyncio
import uuid
from sqlalchemy import select
from book_service.models import Book, BookCategory, Category
from book_service import service as book_service_module

CATEGORIES = [
    "detective", "thriller", "sci-fi", "fantasy", "adventure",
    "horror", "romance", "historical", "biography", "philosophy",
]

BOOKS = [
    # Detective
    ("A Study in Scarlet", "Arthur Conan Doyle", "detective", 3),
    ("The Sign of the Four", "Arthur Conan Doyle", "detective", 3),
    ("The Hound of the Baskervilles", "Arthur Conan Doyle", "detective", 5),
    ("The Valley of Fear", "Arthur Conan Doyle", "detective", 2),
    ("The Adventures of Sherlock Holmes", "Arthur Conan Doyle", "detective", 4),
    ("The Memoirs of Sherlock Holmes", "Arthur Conan Doyle", "detective", 2),
    ("The Return of Sherlock Holmes", "Arthur Conan Doyle", "detective", 3),
    ("His Last Bow", "Arthur Conan Doyle", "detective", 2),
    ("The Case-Book of Sherlock Holmes", "Arthur Conan Doyle", "detective", 2),
    ("Murder on the Orient Express", "Agatha Christie", "detective", 5),
    ("Death on the Nile", "Agatha Christie", "detective", 3),
    ("The Murder of Roger Ackroyd", "Agatha Christie", "detective", 4),
    ("And Then There Were None", "Agatha Christie", "detective", 6),
    ("The ABC Murders", "Agatha Christie", "detective", 2),
    ("The Big Four", "Agatha Christie", "detective", 2),
    ("The Mysterious Affair at Styles", "Agatha Christie", "detective", 2),
    ("Peril at End House", "Agatha Christie", "detective", 2),
    ("Lord Edgware Dies", "Agatha Christie", "detective", 2),
    ("Murder in Mesopotamia", "Agatha Christie", "detective", 2),
    ("The Moving Finger", "Agatha Christie", "detective", 2),
    # Thriller
    ("The Da Vinci Code", "Dan Brown", "thriller", 7),
    ("Angels & Demons", "Dan Brown", "thriller", 5),
    ("Inferno", "Dan Brown", "thriller", 4),
    ("The Lost Symbol", "Dan Brown", "thriller", 4),
    ("Deception Point", "Dan Brown", "thriller", 3),
    ("Digital Fortress", "Dan Brown", "thriller", 3),
    ("Origin", "Dan Brown", "thriller", 4),
    ("The Girl with the Dragon Tattoo", "Stieg Larsson", "thriller", 5),
    ("The Girl Who Played with Fire", "Stieg Larsson", "thriller", 3),
    ("The Girl Who Kicked the Hornet's Nest", "Stieg Larsson", "thriller", 3),
    ("Gone Girl", "Gillian Flynn", "thriller", 4),
    ("Sharp Objects", "Gillian Flynn", "thriller", 3),
    ("Dark Places", "Gillian Flynn", "thriller", 2),
    ("The Silent Patient", "Alex Michaelides", "thriller", 4),
    ("The Maidens", "Alex Michaelides", "thriller", 3),
    ("The Woman in the Window", "A.J. Finn", "thriller", 3),
    ("The Guest List", "Lucy Foley", "thriller", 3),
    ("The Hunting Party", "Lucy Foley", "thriller", 2),
    ("Before I Go to Sleep", "S.J. Watson", "thriller", 2),
    ("Shutter Island", "Dennis Lehane", "thriller", 3),
    ("The Bourne Identity", "Robert Ludlum", "thriller", 4),
    ("The Bourne Supremacy", "Robert Ludlum", "thriller", 3),
    ("The Bourne Ultimatum", "Robert Ludlum", "thriller", 3),
    ("The Hunt for Red October", "Tom Clancy", "thriller", 3),
    ("Patriot Games", "Tom Clancy", "thriller", 2),
    ("Clear and Present Danger", "Tom Clancy", "thriller", 3),
    ("The Silence of the Lambs", "Thomas Harris", "thriller", 4),
    ("Red Dragon", "Thomas Harris", "thriller", 3),
    ("Hannibal", "Thomas Harris", "thriller", 2),
    ("The Firm", "John Grisham", "thriller", 3),
    # Sci-Fi
    ("Dune", "Frank Herbert", "sci-fi", 6),
    ("Dune Messiah", "Frank Herbert", "sci-fi", 3),
    ("Children of Dune", "Frank Herbert", "sci-fi", 3),
    ("Foundation", "Isaac Asimov", "sci-fi", 5),
    ("Foundation and Empire", "Isaac Asimov", "sci-fi", 3),
    ("Second Foundation", "Isaac Asimov", "sci-fi", 3),
    ("I, Robot", "Isaac Asimov", "sci-fi", 4),
    ("The Robots of Dawn", "Isaac Asimov", "sci-fi", 2),
    ("2001: A Space Odyssey", "Arthur C. Clarke", "sci-fi", 4),
    ("Rendezvous with Rama", "Arthur C. Clarke", "sci-fi", 3),
    ("The Left Hand of Darkness", "Ursula K. Le Guin", "sci-fi", 3),
    ("The Dispossessed", "Ursula K. Le Guin", "sci-fi", 2),
    ("Neuromancer", "William Gibson", "sci-fi", 4),
    ("Snow Crash", "Neal Stephenson", "sci-fi", 3),
    ("The Martian", "Andy Weir", "sci-fi", 5),
    ("Project Hail Mary", "Andy Weir", "sci-fi", 5),
    ("Ender's Game", "Orson Scott Card", "sci-fi", 4),
    ("Brave New World", "Aldous Huxley", "sci-fi", 5),
    ("Fahrenheit 451", "Ray Bradbury", "sci-fi", 4),
    ("The Handmaid's Tale", "Margaret Atwood", "sci-fi", 4),
    # Fantasy
    ("The Hobbit", "J.R.R. Tolkien", "fantasy", 6),
    ("The Fellowship of the Ring", "J.R.R. Tolkien", "fantasy", 5),
    ("The Two Towers", "J.R.R. Tolkien", "fantasy", 5),
    ("The Return of the King", "J.R.R. Tolkien", "fantasy", 5),
    ("The Silmarillion", "J.R.R. Tolkien", "fantasy", 3),
    ("A Game of Thrones", "George R.R. Martin", "fantasy", 6),
    ("A Clash of Kings", "George R.R. Martin", "fantasy", 4),
    ("A Storm of Swords", "George R.R. Martin", "fantasy", 4),
    ("A Feast for Crows", "George R.R. Martin", "fantasy", 3),
    ("A Dance with Dragons", "George R.R. Martin", "fantasy", 3),
    ("Harry Potter and the Philosopher's Stone", "J.K. Rowling", "fantasy", 7),
    ("Harry Potter and the Chamber of Secrets", "J.K. Rowling", "fantasy", 5),
    ("Harry Potter and the Prisoner of Azkaban", "J.K. Rowling", "fantasy", 5),
    ("Harry Potter and the Goblet of Fire", "J.K. Rowling", "fantasy", 5),
    ("Harry Potter and the Order of the Phoenix", "J.K. Rowling", "fantasy", 5),
    ("Harry Potter and the Half-Blood Prince", "J.K. Rowling", "fantasy", 5),
    ("Harry Potter and the Deathly Hallows", "J.K. Rowling", "fantasy", 6),
    ("The Name of the Wind", "Patrick Rothfuss", "fantasy", 4),
    ("The Wise Man's Fear", "Patrick Rothfuss", "fantasy", 3),
    ("American Gods", "Neil Gaiman", "fantasy", 3),
    # Horror
    ("The Shining", "Stephen King", "horror", 5),
    ("It", "Stephen King", "horror", 4),
    ("Carrie", "Stephen King", "horror", 3),
    ("Misery", "Stephen King", "horror", 4),
    ("Pet Sematary", "Stephen King", "horror", 3),
    ("Doctor Sleep", "Stephen King", "horror", 3),
    ("The Stand", "Stephen King", "horror", 4),
    ("Salem's Lot", "Stephen King", "horror", 3),
    ("Dracula", "Bram Stoker", "horror", 5),
    ("Frankenstein", "Mary Shelley", "horror", 5),
    ("The Haunting of Hill House", "Shirley Jackson", "horror", 3),
    ("The Exorcist", "William Peter Blatty", "horror", 3),
    ("Bird Box", "Josh Malerman", "horror", 3),
    ("The Road", "Cormac McCarthy", "horror", 3),
    ("House of Leaves", "Mark Z. Danielewski", "horror", 2),
    # Adventure
    ("Treasure Island", "Robert Louis Stevenson", "adventure", 4),
    ("The Adventures of Huckleberry Finn", "Mark Twain", "adventure", 4),
    ("The Call of the Wild", "Jack London", "adventure", 3),
    ("White Fang", "Jack London", "adventure", 3),
    ("Journey to the Center of the Earth", "Jules Verne", "adventure", 3),
    ("Twenty Thousand Leagues Under the Sea", "Jules Verne", "adventure", 4),
    ("Around the World in Eighty Days", "Jules Verne", "adventure", 3),
    ("The Three Musketeers", "Alexandre Dumas", "adventure", 4),
    ("The Count of Monte Cristo", "Alexandre Dumas", "adventure", 5),
    ("King Solomon's Mines", "H. Rider Haggard", "adventure", 2),
    ("The Lost World", "Arthur Conan Doyle", "adventure", 3),
    ("The Odyssey", "Homer", "adventure", 4),
    ("Moby-Dick", "Herman Melville", "adventure", 3),
    ("Robinson Crusoe", "Daniel Defoe", "adventure", 3),
    ("Life of Pi", "Yann Martel", "adventure", 4),
    # Romance
    ("Pride and Prejudice", "Jane Austen", "romance", 5),
    ("Sense and Sensibility", "Jane Austen", "romance", 3),
    ("Emma", "Jane Austen", "romance", 3),
    ("Jane Eyre", "Charlotte Brontë", "romance", 4),
    ("Wuthering Heights", "Emily Brontë", "romance", 4),
    ("Gone with the Wind", "Margaret Mitchell", "romance", 4),
    ("The Notebook", "Nicholas Sparks", "romance", 4),
    ("A Walk to Remember", "Nicholas Sparks", "romance", 3),
    ("Outlander", "Diana Gabaldon", "romance", 4),
    ("The Time Traveler's Wife", "Audrey Niffenegger", "romance", 3),
    ("The Fault in Our Stars", "John Green", "romance", 4),
    ("Anna Karenina", "Leo Tolstoy", "romance", 3),
    ("Romeo and Juliet", "William Shakespeare", "romance", 4),
    ("Twilight", "Stephenie Meyer", "romance", 5),
    ("Fifty Shades of Grey", "E.L. James", "romance", 4),
    # Historical
    ("The Pillars of the Earth", "Ken Follett", "historical", 4),
    ("World Without End", "Ken Follett", "historical", 3),
    ("The Book Thief", "Markus Zusak", "historical", 5),
    ("All the Light We Cannot See", "Anthony Doerr", "historical", 4),
    ("The Nightingale", "Kristin Hannah", "historical", 4),
    ("War and Peace", "Leo Tolstoy", "historical", 3),
    ("The Diary of a Young Girl", "Anne Frank", "historical", 5),
    ("1984", "George Orwell", "historical", 6),
    ("Animal Farm", "George Orwell", "historical", 4),
    ("To Kill a Mockingbird", "Harper Lee", "historical", 5),
    ("The Kite Runner", "Khaled Hosseini", "historical", 4),
    ("A Thousand Splendid Suns", "Khaled Hosseini", "historical", 4),
    ("The Help", "Kathryn Stockett", "historical", 3),
    ("Memoirs of a Geisha", "Arthur Golden", "historical", 3),
    ("Slaughterhouse-Five", "Kurt Vonnegut", "historical", 3),
    # Philosophy
    ("Meditations", "Marcus Aurelius", "philosophy", 4),
    ("Thus Spoke Zarathustra", "Friedrich Nietzsche", "philosophy", 2),
    ("Beyond Good and Evil", "Friedrich Nietzsche", "philosophy", 2),
    ("The Republic", "Plato", "philosophy", 3),
    ("Nicomachean Ethics", "Aristotle", "philosophy", 2),
    ("The Art of War", "Sun Tzu", "philosophy", 5),
    ("The Prince", "Niccolò Machiavelli", "philosophy", 4),
    ("Being and Time", "Martin Heidegger", "philosophy", 1),
    ("Critique of Pure Reason", "Immanuel Kant", "philosophy", 2),
    ("The Stranger", "Albert Camus", "philosophy", 3),
    ("The Myth of Sisyphus", "Albert Camus", "philosophy", 2),
    ("Man's Search for Meaning", "Viktor Frankl", "philosophy", 4),
    ("Sapiens", "Yuval Noah Harari", "philosophy", 5),
    ("The Alchemist", "Paulo Coelho", "philosophy", 5),
    # Biography
    ("Steve Jobs", "Walter Isaacson", "biography", 4),
    ("Einstein: His Life and Universe", "Walter Isaacson", "biography", 3),
    ("Leonardo da Vinci", "Walter Isaacson", "biography", 3),
    ("Elon Musk", "Ashlee Vance", "biography", 4),
    ("Becoming", "Michelle Obama", "biography", 5),
    ("Long Walk to Freedom", "Nelson Mandela", "biography", 3),
    ("I Am Malala", "Malala Yousafzai", "biography", 3),
    ("Educated", "Tara Westover", "biography", 4),
    ("Born a Crime", "Trevor Noah", "biography", 3),
    ("The Autobiography of Malcolm X", "Malcolm X", "biography", 3),
    ("Open", "Andre Agassi", "biography", 2),
    ("Shoe Dog", "Phil Knight", "biography", 4),
    ("When Breath Becomes Air", "Paul Kalanithi", "biography", 3),
    ("Unbroken", "Laura Hillenbrand", "biography", 3),
    # Extra books to reach 200
    ("The Girl on the Train", "Paula Hawkins", "thriller", 4),
    ("Big Little Lies", "Liane Moriarty", "thriller", 3),
    ("The Paris Apartment", "Lucy Foley", "thriller", 2),
    ("The Sanatorium", "Sarah Pearse", "thriller", 2),
    ("Recursion", "Blake Crouch", "sci-fi", 3),
    ("Dark Matter", "Blake Crouch", "sci-fi", 4),
    ("The Three-Body Problem", "Liu Cixin", "sci-fi", 4),
    ("The Dark Forest", "Liu Cixin", "sci-fi", 3),
    ("Death's End", "Liu Cixin", "sci-fi", 3),
    ("The Lies of Locke Lamora", "Scott Lynch", "fantasy", 3),
    ("The Final Empire", "Brandon Sanderson", "fantasy", 4),
    ("The Well of Ascension", "Brandon Sanderson", "fantasy", 3),
    ("The Hero of Ages", "Brandon Sanderson", "fantasy", 3),
    ("The Way of Kings", "Brandon Sanderson", "fantasy", 4),
    ("Words of Radiance", "Brandon Sanderson", "fantasy", 3),
    ("The Picture of Dorian Gray", "Oscar Wilde", "philosophy", 3),
    ("The Art of Happiness", "Dalai Lama", "philosophy", 2),
    ("The Riddle-Master of Hed", "Patricia A. McKillip", "fantasy", 2),
    ("The Phantom Tollbooth", "Norton Juster", "adventure", 2),
    ("The Moonstone", "Wilkie Collins", "detective", 3),
    ("The Maltese Falcon", "Dashiell Hammett", "detective", 3),
    ("The Big Sleep", "Raymond Chandler", "detective", 3),
]


async def seed():
    async with book_service_module.async_session_factory() as session:
        cat_map = {}
        for name in CATEGORIES:
            result = await session.execute(select(Category).where(Category.name == name))
            cat = result.scalar_one_or_none()
            if not cat:
                cat = Category(id=str(uuid.uuid4()), name=name)
                session.add(cat)
                await session.flush()
            cat_map[name] = cat.id

        count = 0
        for title, author, cat_name, copies in BOOKS:
            dup = await session.execute(select(Book).where(Book.title == title, Book.author == author))
            if dup.scalar_one_or_none():
                continue

            book = Book(
                id=str(uuid.uuid4()),
                title=title,
                author=author,
                isbn=str(uuid.uuid4().int)[:13],
                description=f"{title} by {author} — a great read in the {cat_name} genre.",
                total_copies=copies,
                available_copies=copies,
            )
            session.add(book)
            await session.flush()

            session.add(BookCategory(book_id=book.id, category_id=cat_map[cat_name]))
            count += 1

        await session.commit()
        print(f"Seeded {count} books across {len(CATEGORIES)} categories.")


asyncio.run(seed())
