import asyncio
import json
import urllib.request
import uuid
from sqlalchemy import select
from shared.database import BookRentalModelBase
from book_service.models import Book, BookCategory, Category
from book_service import service as book_service_module


def fetch_ol_covers(isbns: list[str]) -> dict[str, str | None]:
    if not isbns:
        return {}
    batch_size = 50
    result: dict[str, str | None] = {}
    for i in range(0, len(isbns), batch_size):
        batch = isbns[i:i + batch_size]
        keys = ",".join(f"ISBN:{isbn}" for isbn in batch)
        url = f"https://openlibrary.org/api/books?bibkeys={keys}&format=json&jscmd=data"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "BookRentalApp/1.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read())
            for isbn in batch:
                entry = data.get(f"ISBN:{isbn}", {})
                cover = entry.get("cover", {}) if isinstance(entry, dict) else {}
                large = cover.get("large") or cover.get("medium") or cover.get("small")
                result[isbn] = large
        except Exception as e:
            print(f"  Warning: OL API failed for batch: {e}")
            for isbn in batch:
                result[isbn] = None
    return result

CATEGORIES = [
    "detective", "thriller", "sci-fi", "fantasy", "adventure",
    "horror", "romance", "historical", "biography", "philosophy",
    "robotics", "mathematics", "ai-computer-science",
]

BOOKS = [
    # Detective
    ("A Study in Scarlet", "Arthur Conan Doyle", "detective", 3, "9780140437743"),
    ("The Sign of the Four", "Arthur Conan Doyle", "detective", 3, "9780140437729"),
    ("The Hound of the Baskervilles", "Arthur Conan Doyle", "detective", 5, "9780140437866"),
    ("The Valley of Fear", "Arthur Conan Doyle", "detective", 2, None),
    ("The Adventures of Sherlock Holmes", "Arthur Conan Doyle", "detective", 4, "9780140437712"),
    ("The Memoirs of Sherlock Holmes", "Arthur Conan Doyle", "detective", 2, None),
    ("The Return of Sherlock Holmes", "Arthur Conan Doyle", "detective", 3, None),
    ("His Last Bow", "Arthur Conan Doyle", "detective", 2, None),
    ("The Case-Book of Sherlock Holmes", "Arthur Conan Doyle", "detective", 2, None),
    ("Murder on the Orient Express", "Agatha Christie", "detective", 5, "9780007527502"),
    ("Death on the Nile", "Agatha Christie", "detective", 3, "9780007527540"),
    ("The Murder of Roger Ackroyd", "Agatha Christie", "detective", 4, "9780007527526"),
    ("And Then There Were None", "Agatha Christie", "detective", 6, "9780008123208"),
    ("The ABC Murders", "Agatha Christie", "detective", 2, "9780007527557"),
    ("The Big Four", "Agatha Christie", "detective", 2, None),
    ("The Mysterious Affair at Styles", "Agatha Christie", "detective", 2, None),
    ("Peril at End House", "Agatha Christie", "detective", 2, None),
    ("Lord Edgware Dies", "Agatha Christie", "detective", 2, None),
    ("Murder in Mesopotamia", "Agatha Christie", "detective", 2, None),
    ("The Moving Finger", "Agatha Christie", "detective", 2, None),
    # Thriller
    ("The Da Vinci Code", "Dan Brown", "thriller", 7, "9780307474278"),
    ("Angels & Demons", "Dan Brown", "thriller", 5, "9780671027360"),
    ("Inferno", "Dan Brown", "thriller", 4, None),
    ("The Lost Symbol", "Dan Brown", "thriller", 4, None),
    ("Deception Point", "Dan Brown", "thriller", 3, None),
    ("Digital Fortress", "Dan Brown", "thriller", 3, None),
    ("Origin", "Dan Brown", "thriller", 4, None),
    ("The Girl with the Dragon Tattoo", "Stieg Larsson", "thriller", 5, "9780307454546"),
    ("The Girl Who Played with Fire", "Stieg Larsson", "thriller", 3, "9780307454553"),
    ("The Girl Who Kicked the Hornet's Nest", "Stieg Larsson", "thriller", 3, "9780307454560"),
    ("Gone Girl", "Gillian Flynn", "thriller", 4, "9780307588371"),
    ("Sharp Objects", "Gillian Flynn", "thriller", 3, None),
    ("Dark Places", "Gillian Flynn", "thriller", 2, None),
    ("The Silent Patient", "Alex Michaelides", "thriller", 4, "9781250301697"),
    ("The Maidens", "Alex Michaelides", "thriller", 3, None),
    ("The Woman in the Window", "A.J. Finn", "thriller", 3, None),
    ("The Guest List", "Lucy Foley", "thriller", 3, None),
    ("The Hunting Party", "Lucy Foley", "thriller", 2, None),
    ("Before I Go to Sleep", "S.J. Watson", "thriller", 2, None),
    ("Shutter Island", "Dennis Lehane", "thriller", 3, "9780688163172"),
    ("The Bourne Identity", "Robert Ludlum", "thriller", 4, None),
    ("The Bourne Supremacy", "Robert Ludlum", "thriller", 3, None),
    ("The Bourne Ultimatum", "Robert Ludlum", "thriller", 3, None),
    ("The Hunt for Red October", "Tom Clancy", "thriller", 3, None),
    ("Patriot Games", "Tom Clancy", "thriller", 2, None),
    ("Clear and Present Danger", "Tom Clancy", "thriller", 3, None),
    ("The Silence of the Lambs", "Thomas Harris", "thriller", 4, "9780312924584"),
    ("Red Dragon", "Thomas Harris", "thriller", 3, None),
    ("Hannibal", "Thomas Harris", "thriller", 2, None),
    ("The Firm", "John Grisham", "thriller", 3, "9780385416344"),
    # Sci-Fi
    ("Dune", "Frank Herbert", "sci-fi", 6, "9780441013593"),
    ("Dune Messiah", "Frank Herbert", "sci-fi", 3, None),
    ("Children of Dune", "Frank Herbert", "sci-fi", 3, None),
    ("Foundation", "Isaac Asimov", "sci-fi", 5, "9780553293357"),
    ("Foundation and Empire", "Isaac Asimov", "sci-fi", 3, None),
    ("Second Foundation", "Isaac Asimov", "sci-fi", 3, None),
    ("I, Robot", "Isaac Asimov", "sci-fi", 4, "9780553294385"),
    ("The Robots of Dawn", "Isaac Asimov", "sci-fi", 2, None),
    ("2001: A Space Odyssey", "Arthur C. Clarke", "sci-fi", 4, "9780451457998"),
    ("Rendezvous with Rama", "Arthur C. Clarke", "sci-fi", 3, None),
    ("The Left Hand of Darkness", "Ursula K. Le Guin", "sci-fi", 3, None),
    ("The Dispossessed", "Ursula K. Le Guin", "sci-fi", 2, None),
    ("Neuromancer", "William Gibson", "sci-fi", 4, "9780441569595"),
    ("Snow Crash", "Neal Stephenson", "sci-fi", 3, "9780553380958"),
    ("The Martian", "Andy Weir", "sci-fi", 5, "9780553418026"),
    ("Project Hail Mary", "Andy Weir", "sci-fi", 5, "9780593135204"),
    ("Ender's Game", "Orson Scott Card", "sci-fi", 4, "9780812550702"),
    ("Brave New World", "Aldous Huxley", "sci-fi", 5, "9780060850524"),
    ("Fahrenheit 451", "Ray Bradbury", "sci-fi", 4, "9781451673319"),
    ("The Handmaid's Tale", "Margaret Atwood", "sci-fi", 4, "9780385490818"),
    # Fantasy
    ("The Hobbit", "J.R.R. Tolkien", "fantasy", 6, "9780547928227"),
    ("The Fellowship of the Ring", "J.R.R. Tolkien", "fantasy", 5, "9780547928210"),
    ("The Two Towers", "J.R.R. Tolkien", "fantasy", 5, "9780547928203"),
    ("The Return of the King", "J.R.R. Tolkien", "fantasy", 5, "9780547928197"),
    ("The Silmarillion", "J.R.R. Tolkien", "fantasy", 3, None),
    ("A Game of Thrones", "George R.R. Martin", "fantasy", 6, "9780553593716"),
    ("A Clash of Kings", "George R.R. Martin", "fantasy", 4, "9780553381696"),
    ("A Storm of Swords", "George R.R. Martin", "fantasy", 4, "9780553381702"),
    ("A Feast for Crows", "George R.R. Martin", "fantasy", 3, None),
    ("A Dance with Dragons", "George R.R. Martin", "fantasy", 3, None),
    ("Harry Potter and the Philosopher's Stone", "J.K. Rowling", "fantasy", 7, "9780747532743"),
    ("Harry Potter and the Chamber of Secrets", "J.K. Rowling", "fantasy", 5, "9780747538486"),
    ("Harry Potter and the Prisoner of Azkaban", "J.K. Rowling", "fantasy", 5, "9780747542155"),
    ("Harry Potter and the Goblet of Fire", "J.K. Rowling", "fantasy", 5, "9780747546245"),
    ("Harry Potter and the Order of the Phoenix", "J.K. Rowling", "fantasy", 5, "9780747551003"),
    ("Harry Potter and the Half-Blood Prince", "J.K. Rowling", "fantasy", 5, "9780747581086"),
    ("Harry Potter and the Deathly Hallows", "J.K. Rowling", "fantasy", 6, "9780747591054"),
    ("The Name of the Wind", "Patrick Rothfuss", "fantasy", 4, "9780756404741"),
    ("The Wise Man's Fear", "Patrick Rothfuss", "fantasy", 3, None),
    ("American Gods", "Neil Gaiman", "fantasy", 3, "9780062572110"),
    # Horror
    ("The Shining", "Stephen King", "horror", 5, "9780345806789"),
    ("It", "Stephen King", "horror", 4, "9781501142970"),
    ("Carrie", "Stephen King", "horror", 3, "9780307743686"),
    ("Misery", "Stephen King", "horror", 4, None),
    ("Pet Sematary", "Stephen King", "horror", 3, None),
    ("Doctor Sleep", "Stephen King", "horror", 3, None),
    ("The Stand", "Stephen King", "horror", 4, None),
    ("Salem's Lot", "Stephen King", "horror", 3, None),
    ("Dracula", "Bram Stoker", "horror", 5, "9780486411095"),
    ("Frankenstein", "Mary Shelley", "horror", 5, "9780486282114"),
    ("The Haunting of Hill House", "Shirley Jackson", "horror", 3, None),
    ("The Exorcist", "William Peter Blatty", "horror", 3, "9780061007224"),
    ("Bird Box", "Josh Malerman", "horror", 3, None),
    ("The Road", "Cormac McCarthy", "horror", 3, None),
    ("House of Leaves", "Mark Z. Danielewski", "horror", 2, None),
    # Adventure
    ("Treasure Island", "Robert Louis Stevenson", "adventure", 4, "9780140366722"),
    ("The Adventures of Huckleberry Finn", "Mark Twain", "adventure", 4, "9780142437179"),
    ("The Call of the Wild", "Jack London", "adventure", 3, "9780140366692"),
    ("White Fang", "Jack London", "adventure", 3, None),
    ("Journey to the Center of the Earth", "Jules Verne", "adventure", 3, "9780140022654"),
    ("Twenty Thousand Leagues Under the Sea", "Jules Verne", "adventure", 4, "9780140334806"),
    ("Around the World in Eighty Days", "Jules Verne", "adventure", 3, None),
    ("The Three Musketeers", "Alexandre Dumas", "adventure", 4, "9780140440255"),
    ("The Count of Monte Cristo", "Alexandre Dumas", "adventure", 5, "9780140449265"),
    ("King Solomon's Mines", "H. Rider Haggard", "adventure", 2, None),
    ("The Lost World", "Arthur Conan Doyle", "adventure", 3, None),
    ("The Odyssey", "Homer", "adventure", 4, None),
    ("Moby-Dick", "Herman Melville", "adventure", 3, "9780142437247"),
    ("Robinson Crusoe", "Daniel Defoe", "adventure", 3, None),
    ("Life of Pi", "Yann Martel", "adventure", 4, "9780770430078"),
    # Romance
    ("Pride and Prejudice", "Jane Austen", "romance", 5, "9780141439518"),
    ("Sense and Sensibility", "Jane Austen", "romance", 3, None),
    ("Emma", "Jane Austen", "romance", 3, None),
    ("Jane Eyre", "Charlotte Brontë", "romance", 4, "9780141441146"),
    ("Wuthering Heights", "Emily Brontë", "romance", 4, "9780141439556"),
    ("Gone with the Wind", "Margaret Mitchell", "romance", 4, "9781451635621"),
    ("The Notebook", "Nicholas Sparks", "romance", 4, "9781455582877"),
    ("A Walk to Remember", "Nicholas Sparks", "romance", 3, None),
    ("Outlander", "Diana Gabaldon", "romance", 4, None),
    ("The Time Traveler's Wife", "Audrey Niffenegger", "romance", 3, None),
    ("The Fault in Our Stars", "John Green", "romance", 4, "9780525478812"),
    ("Anna Karenina", "Leo Tolstoy", "romance", 3, None),
    ("Romeo and Juliet", "William Shakespeare", "romance", 4, None),
    ("Twilight", "Stephenie Meyer", "romance", 5, "9780316015844"),
    ("Fifty Shades of Grey", "E.L. James", "romance", 4, None),
    # Historical
    ("The Pillars of the Earth", "Ken Follett", "historical", 4, None),
    ("World Without End", "Ken Follett", "historical", 3, None),
    ("The Book Thief", "Markus Zusak", "historical", 5, "9780375842207"),
    ("All the Light We Cannot See", "Anthony Doerr", "historical", 4, "9781476746586"),
    ("The Nightingale", "Kristin Hannah", "historical", 4, None),
    ("War and Peace", "Leo Tolstoy", "historical", 3, "9780140447934"),
    ("The Diary of a Young Girl", "Anne Frank", "historical", 5, "9780553577129"),
    ("1984", "George Orwell", "historical", 6, "9780451524935"),
    ("Animal Farm", "George Orwell", "historical", 4, "9780451526342"),
    ("To Kill a Mockingbird", "Harper Lee", "historical", 5, "9780061120084"),
    ("The Kite Runner", "Khaled Hosseini", "historical", 4, "9781594480003"),
    ("A Thousand Splendid Suns", "Khaled Hosseini", "historical", 4, None),
    ("The Help", "Kathryn Stockett", "historical", 3, None),
    ("Memoirs of a Geisha", "Arthur Golden", "historical", 3, None),
    ("Slaughterhouse-Five", "Kurt Vonnegut", "historical", 3, "9780385333849"),
    # Philosophy
    ("Meditations", "Marcus Aurelius", "philosophy", 4, "9780140449333"),
    ("Thus Spoke Zarathustra", "Friedrich Nietzsche", "philosophy", 2, "9780140441185"),
    ("Beyond Good and Evil", "Friedrich Nietzsche", "philosophy", 2, None),
    ("The Republic", "Plato", "philosophy", 3, "9780140455112"),
    ("Nicomachean Ethics", "Aristotle", "philosophy", 2, None),
    ("The Art of War", "Sun Tzu", "philosophy", 5, "9781590302255"),
    ("The Prince", "Niccolò Machiavelli", "philosophy", 4, "9780140449159"),
    ("Being and Time", "Martin Heidegger", "philosophy", 1, None),
    ("Critique of Pure Reason", "Immanuel Kant", "philosophy", 2, None),
    ("The Stranger", "Albert Camus", "philosophy", 3, "9780679720201"),
    ("The Myth of Sisyphus", "Albert Camus", "philosophy", 2, None),
    ("Man's Search for Meaning", "Viktor Frankl", "philosophy", 4, "9780807014295"),
    ("Sapiens", "Yuval Noah Harari", "philosophy", 5, "9780062316110"),
    ("The Alchemist", "Paulo Coelho", "philosophy", 5, "9780062502174"),
    # Biography
    ("Steve Jobs", "Walter Isaacson", "biography", 4, "9781451648539"),
    ("Einstein: His Life and Universe", "Walter Isaacson", "biography", 3, None),
    ("Leonardo da Vinci", "Walter Isaacson", "biography", 3, None),
    ("Elon Musk", "Ashlee Vance", "biography", 4, None),
    ("Becoming", "Michelle Obama", "biography", 5, "9781524763138"),
    ("Long Walk to Freedom", "Nelson Mandela", "biography", 3, None),
    ("I Am Malala", "Malala Yousafzai", "biography", 3, None),
    ("Educated", "Tara Westover", "biography", 4, "9780399590504"),
    ("Born a Crime", "Trevor Noah", "biography", 3, "9780399588174"),
    ("The Autobiography of Malcolm X", "Malcolm X", "biography", 3, None),
    ("Open", "Andre Agassi", "biography", 2, None),
    ("Shoe Dog", "Phil Knight", "biography", 4, "9781471146708"),
    ("When Breath Becomes Air", "Paul Kalanithi", "biography", 3, None),
    ("Unbroken", "Laura Hillenbrand", "biography", 3, None),
    # Extra books to reach 200
    ("The Girl on the Train", "Paula Hawkins", "thriller", 4, "9781594634024"),
    ("Big Little Lies", "Liane Moriarty", "thriller", 3, None),
    ("The Paris Apartment", "Lucy Foley", "thriller", 2, None),
    ("The Sanatorium", "Sarah Pearse", "thriller", 2, None),
    ("Recursion", "Blake Crouch", "sci-fi", 3, None),
    ("Dark Matter", "Blake Crouch", "sci-fi", 4, None),
    ("The Three-Body Problem", "Liu Cixin", "sci-fi", 4, None),
    ("The Dark Forest", "Liu Cixin", "sci-fi", 3, None),
    ("Death's End", "Liu Cixin", "sci-fi", 3, None),
    ("The Lies of Locke Lamora", "Scott Lynch", "fantasy", 3, None),
    ("The Final Empire", "Brandon Sanderson", "fantasy", 4, None),
    ("The Well of Ascension", "Brandon Sanderson", "fantasy", 3, None),
    ("The Hero of Ages", "Brandon Sanderson", "fantasy", 3, None),
    ("The Way of Kings", "Brandon Sanderson", "fantasy", 4, None),
    ("Words of Radiance", "Brandon Sanderson", "fantasy", 3, None),
    ("The Picture of Dorian Gray", "Oscar Wilde", "philosophy", 3, None),
    ("The Art of Happiness", "Dalai Lama", "philosophy", 2, None),
    ("The Riddle-Master of Hed", "Patricia A. McKillip", "fantasy", 2, None),
    ("The Phantom Tollbooth", "Norton Juster", "adventure", 2, None),
    ("The Moonstone", "Wilkie Collins", "detective", 3, None),
    ("The Maltese Falcon", "Dashiell Hammett", "detective", 3, None),
    ("The Big Sleep", "Raymond Chandler", "detective", 3, None),
    # Robotics
    ("Introduction to Robotics", "John J. Craig", "robotics", 3, "9780201543612"),
    ("Probabilistic Robotics", "Sebastian Thrun", "robotics", 3, "9780262201629"),
    ("Robotics: Modelling, Planning and Control", "Bruno Siciliano", "robotics", 2, "9781846286414"),
    ("The Robotics Primer", "Maja J. Matari\u0107", "robotics", 3, "9780262633543"),
    ("Robot Building for Beginners", "David Cook", "robotics", 2, "9781484213595"),
    ("Learning Robotics Using Python", "Lentin Joseph", "robotics", 2, "9781783287536"),
    ("ROS Robotics Projects", "Lentin Joseph", "robotics", 2, "9781783554713"),
    ("Robots and Empire", "Isaac Asimov", "robotics", 3, "9780553381641"),
    ("Robot Visions", "Isaac Asimov", "robotics", 2, "9780451450647"),
    ("Modern Robotics", "Kevin M. Lynch", "robotics", 3, "9781107156302"),
    ("Autonomous Mobile Robots", "Roland Siegwart", "robotics", 2, "9780262037297"),
    ("Programming Robots with ROS", "Morgan Quigley", "robotics", 2, "9781449323899"),
    ("Make: Getting Started with Arduino", "Massimo Banzi", "robotics", 3, "9781449309879"),
    ("Sensors for Mobile Robots", "H.R. Everett", "robotics", 2, "9781568810485"),
    ("Robot Operating System for Absolute Beginners", "Lentin Joseph", "robotics", 2, "9781484234507"),
    ("Underwater Robotics", "Steven W. Moore", "robotics", 2, "9780984173745"),
    # Mathematics
    ("G\u00f6del, Escher, Bach", "Douglas Hofstadter", "mathematics", 4, "9780465026562"),
    ("Fermat's Enigma", "Simon Singh", "mathematics", 3, "9780140145780"),
    ("The Code Book", "Simon Singh", "mathematics", 3, "9780385495325"),
    ("Flatland", "Edwin A. Abbott", "mathematics", 3, "9780486272634"),
    ("Chaos: Making a New Science", "James Gleick", "mathematics", 3, "9780143113453"),
    ("The Man Who Knew Infinity", "Robert Kanigel", "mathematics", 3, "9780684825919"),
    ("Prime Obsession", "John Derbyshire", "mathematics", 2, "9780452285255"),
    ("Journey Through Genius", "William Dunham", "mathematics", 2, "9780140147395"),
    ("How Not to Be Wrong", "Jordan Ellenberg", "mathematics", 3, "9780143127535"),
    ("Infinite Powers", "Steven Strogatz", "mathematics", 3, "9781328879981"),
    ("Humble Pi", "Matt Parker", "mathematics", 2, "9780241360231"),
    ("The Joy of x", "Steven Strogatz", "mathematics", 3, "9780544105850"),
    ("A History of Mathematics", "Carl B. Boyer", "mathematics", 2, "9780471543978"),
    ("The Mathematical Universe", "John D. Barrow", "mathematics", 2, "9780679743231"),
    ("Things to Make and Do in the Fourth Dimension", "Matt Parker", "mathematics", 2, "9780374535632"),
    ("The Art of Mathematics", "B\u00e9la Bollob\u00e1s", "mathematics", 2, "9780521693950"),
    # AI / Computer Science
    ("Artificial Intelligence: A Modern Approach", "Stuart Russell", "ai-computer-science", 4, "9780134610993"),
    ("Deep Learning", "Ian Goodfellow", "ai-computer-science", 3, "9780262035613"),
    ("Introduction to Algorithms", "Thomas H. Cormen", "ai-computer-science", 3, "9780262033848"),
    ("The Pragmatic Programmer", "David Thomas", "ai-computer-science", 4, "9780135957059"),
    ("Clean Code", "Robert C. Martin", "ai-computer-science", 4, "9780132350884"),
    ("Structure and Interpretation of Computer Programs", "Harold Abelson", "ai-computer-science", 3, "9780262510875"),
    ("Design Patterns", "Erich Gamma", "ai-computer-science", 3, "9780201633610"),
    ("The Mythical Man-Month", "Frederick P. Brooks", "ai-computer-science", 2, "9780201835953"),
    ("Code Complete", "Steve McConnell", "ai-computer-science", 3, "9780735619678"),
    ("The C Programming Language", "Brian W. Kernighan", "ai-computer-science", 4, "9780131101630"),
    ("Python Crash Course", "Eric Matthes", "ai-computer-science", 4, "9781593279288"),
    ("Computer Networking: A Top-Down Approach", "James F. Kurose", "ai-computer-science", 2, "9780133594140"),
    ("Operating System Concepts", "Abraham Silberschatz", "ai-computer-science", 2, "9781119800361"),
    ("Database System Concepts", "Abraham Silberschatz", "ai-computer-science", 2, "9781260515043"),
    ("The Art of Computer Programming, Vol. 1", "Donald E. Knuth", "ai-computer-science", 2, "9780201896831"),
    ("Don't Make Me Think", "Steve Krug", "ai-computer-science", 3, "9780321965516"),
]


async def seed():
    engine = book_service_module.engine
    async_session_factory = book_service_module.async_session_factory
    async with engine.begin() as conn:
        await conn.run_sync(BookRentalModelBase.metadata.create_all)

    all_isbns = [isbn for _, _, _, _, isbn in BOOKS if isbn]
    print(f"Fetching cover URLs for {len(all_isbns)} ISBNs from Open Library…")
    ol_covers = fetch_ol_covers(all_isbns)
    real_covers = sum(1 for v in ol_covers.values() if v)
    print(f"  Found {real_covers} real covers, {len(all_isbns) - real_covers} without.")

    async with async_session_factory() as session:
        cat_map = {}
        for name in CATEGORIES:
            result = await session.execute(select(Category).where(Category.name == name))
            cat = result.scalar_one_or_none()
            if not cat:
                cat = Category(name=name)
                session.add(cat)
                await session.flush()
            cat_map[name] = cat.id

        count = 0
        for title, author, cat_name, copies, known_isbn in BOOKS:
            dup = await session.execute(select(Book).where(Book.title == title, Book.author == author))
            if dup.scalar_one_or_none():
                continue

            isbn = known_isbn or str(uuid.uuid4().int)[:13]
            cover_url = ol_covers.get(known_isbn) if known_isbn else None
            book = Book(
                id=str(uuid.uuid4()),
                title=title,
                author=author,
                isbn=isbn,
                cover_url=cover_url,
                description=f"{title} by {author} \u2014 a great read in the {cat_name} genre.",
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
