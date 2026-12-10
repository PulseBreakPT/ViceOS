import { Link } from "react-router-dom";
import { usePage } from "@/lib/page";

export default function NotFound() {
  usePage("Page not found", "wine");
  return (
    <div className="wrap page-head pb-24" data-testid="not-found-page">
      <header className="vice-banner vice-banner--page" data-testid="page-banner">
        <p className="d4 m-0">Error 404</p>
        <h1 className="d1 m-0">Off the map</h1>
        <p className="lead m-0">This page does not exist in the companion.</p>
      </header>
      <div className="flex flex-wrap gap-3 mt-[calc(var(--u)*8)]">
        <Link to="/" className="btn" data-testid="not-found-home-link">Back to home</Link>
        <Link to="/map" className="btn btn--ghost" data-testid="not-found-map-link">Open the map</Link>
      </div>
    </div>
  );
}
