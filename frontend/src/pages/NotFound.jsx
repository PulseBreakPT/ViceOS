import { Link } from "react-router-dom";
import { usePage } from "@/lib/page";

const BLOCKS = [38, 64, 50, 82, 44, 70, 34, 58, 90, 48, 66, 40];

export default function NotFound() {
  usePage("Page not found", "wine");
  return (
    <div className="wrap page-head" data-testid="not-found-page">
      <div className="lost">
        <p className="lost__code" aria-hidden="true">404</p>
        <div className="lost__skyline" aria-hidden="true">{BLOCKS.map((h, i) => <i key={i} style={{ height: `${h}%` }} />)}</div>
        <div className="lost__copy">
          <p className="m-0">Error 404</p>
          <h1 className="lost__title">Off the map</h1>
          <p className="lead m-0">This page does not exist in the companion.</p>
          <div className="flex flex-wrap gap-3 mt-[calc(var(--u)*6)]">
            <Link to="/" className="btn" data-testid="not-found-home-link">Back to home</Link>
            <Link to="/map" className="btn btn--ghost" data-testid="not-found-map-link">Open the map</Link>
          </div>
        </div>
      </div>
    </div>
  );
}
