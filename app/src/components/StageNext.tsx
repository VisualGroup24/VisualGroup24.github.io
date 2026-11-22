import { Link } from "react-router-dom";
import { buildFilterSearch } from "../lib/filterUrl";
import { useJourney } from "../state/journey";

type Props = {
  to: string;
  label: string;
};

/**
 * End-of-scroll navigation for narrow screens. The same destination sits in the
 * stage header, but on a phone that header is a long way above the final panel.
 * Hidden on desktop, where the header CTA is always in view.
 */
export default function StageNext({ to, label }: Props) {
  const brief = useJourney();
  const search = buildFilterSearch(brief);

  return (
    <div className="stage-next">
      <Link className="stage-next-btn" to={{ pathname: to, search }}>
        {label} <span aria-hidden="true">→</span>
      </Link>
    </div>
  );
}
