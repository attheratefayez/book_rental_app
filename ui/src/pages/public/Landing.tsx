import { Link } from "react-router-dom";
import { BookOpen, ArrowRight, Search, Shield, BookmarkCheck } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ROUTES } from "@/lib/constants";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Card, CardContent } from "@/components/ui/card";

export function Landing() {
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState("");

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`${ROUTES.BOOKS}?search=${encodeURIComponent(searchQuery.trim())}`);
    }
  };

  return (
    <div className="relative min-h-screen">
      <div
        className="fixed inset-0 bg-cover bg-center bg-no-repeat blur-sm"
        style={{ backgroundImage: "url('https://images.unsplash.com/photo-1722182877533-7378b60bf1e8?q=80&w=1920')" }}
      />
      <div className="fixed inset-0 bg-gradient-to-b from-[#0a0a0a]/92 via-[#141414]/90 to-[#0a0a0a]/95" />
      <div className="relative z-10">
        <section className="py-24 md:py-36">
          <div className="container flex flex-col items-center justify-center text-center">
            <div className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-1.5 text-sm text-foreground/80 backdrop-blur-sm mb-8">
              <BookOpen className="h-4 w-4" /> Your next great read awaits
            </div>

            <h1 className="text-4xl md:text-6xl font-bold text-foreground max-w-3xl leading-tight">
              Discover, Rent,{" "}
              <span className="text-accent">Read</span>
            </h1>

            <p className="mt-6 text-lg text-foreground/70 max-w-xl">
              The modern book rental platform. Browse thousands of titles, rent your favorites, and return them when you're done.
            </p>

            <form onSubmit={handleSearch} className="mt-10 w-full max-w-lg">
              <div className="relative">
                <Search className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
                <Input
                  placeholder="Search by title, author, or category..."
                  className="h-14 pl-12 pr-32 rounded-xl bg-card/95 border-0 text-base shadow-lg"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
                <Button
                  type="submit"
                  size="lg"
                  className="absolute right-2 top-1/2 -translate-y-1/2 rounded-lg"
                >
                  Search
                </Button>
              </div>
            </form>

            <div className="mt-8 flex items-center gap-6 text-sm text-foreground/60">
              <span>Popular: Dune, 1984, The Hobbit, Foundation</span>
            </div>
          </div>
        </section>

        <section className="py-20">
          <div className="container">
            <div className="text-center mb-16">
              <h2 className="text-3xl font-bold text-foreground">Why BookRental?</h2>
              <p className="mt-4 text-muted-foreground max-w-lg mx-auto">
                A seamless rental experience for book lovers everywhere.
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              <Card className="border border-border bg-card shadow-lg">
                <CardContent className="pt-8 text-center">
                  <div className="mx-auto w-14 h-14 rounded-2xl bg-primary/20 flex items-center justify-center mb-6">
                    <Search className="h-7 w-7 text-primary" />
                  </div>
                  <h3 className="text-xl font-semibold mb-3 text-card-foreground">Browse & Discover</h3>
                  <p className="text-muted-foreground">
                    Search by title, author, or category. Find your next favorite book in seconds.
                  </p>
                </CardContent>
              </Card>

              <Card className="border border-border bg-card shadow-lg">
                <CardContent className="pt-8 text-center">
                  <div className="mx-auto w-14 h-14 rounded-2xl bg-accent/20 flex items-center justify-center mb-6">
                    <BookmarkCheck className="h-7 w-7 text-accent" />
                  </div>
                  <h3 className="text-xl font-semibold mb-3 text-card-foreground">Rent with Ease</h3>
                  <p className="text-muted-foreground">
                    Rent books for 1 to 30 days. Track your rentals and due dates from your dashboard.
                  </p>
                </CardContent>
              </Card>

              <Card className="border border-border bg-card shadow-lg">
                <CardContent className="pt-8 text-center">
                  <div className="mx-auto w-14 h-14 rounded-2xl bg-emerald-500/20 flex items-center justify-center mb-6">
                    <Shield className="h-7 w-7 text-emerald-400" />
                  </div>
                  <h3 className="text-xl font-semibold mb-3 text-card-foreground">Simple Returns</h3>
                  <p className="text-muted-foreground">
                    Return books at any time. Our staff handles the rest. No late fees, no hassle.
                  </p>
                </CardContent>
              </Card>
            </div>
          </div>
        </section>

        <section className="py-20">
          <div className="container text-center">
            <h2 className="text-3xl font-bold text-foreground mb-4">Ready to Start Reading?</h2>
            <p className="text-foreground/60 mb-8 max-w-md mx-auto">
              Join thousands of readers. Sign up for free and start renting books today.
            </p>
            <div className="flex items-center justify-center gap-4">
              <Link to={ROUTES.SIGNUP}>
                <Button size="lg" className="bg-accent hover:bg-accent/90 text-accent-foreground shadow-lg">
                  Get Started <ArrowRight className="ml-2 h-5 w-5" />
                </Button>
              </Link>
              <Link to={ROUTES.BOOKS}>
                <Button size="lg" variant="outline" className="border-white/30 text-foreground hover:bg-white/10">
                  Browse Books
                </Button>
              </Link>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
