import { Link } from "react-router-dom";
import { buildFilterSearch } from "../lib/filterUrl";
import { useJourney } from "../state/journey";

type Props = {
  to: string;
  label: string;
};

/**
 * End-of-scroll navigation for narrow screens. The same destination is offered
 * at the top of the page — the stage header CTA, or the welcome hero's primary
 * button — but on a phone that is a long scroll away from the end. Hidden on
 * desktop, where the top CTA is always in view.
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
