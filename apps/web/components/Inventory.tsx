import type { PackageItem } from "../lib/api";
import { PIN_LABELS } from "../lib/ui";

export function Inventory({ packages }: { packages: PackageItem[] }) {
  return (
    <div className="table-wrap">
      <table className="inv">
        <thead>
          <tr>
            <th>Package</th>
            <th>Version / spec</th>
            <th>Ecosystem</th>
            <th>Scope</th>
            <th>Pinning</th>
            <th>Line</th>
          </tr>
        </thead>
        <tbody>
          {packages.map((pkg, i) => (
            <tr key={`${pkg.ecosystem}-${pkg.name}-${i}`}>
              <td className="pkg">
                {pkg.name}
                {pkg.is_dev ? <span className="tag" style={{ marginLeft: 8 }}>dev</span> : null}
              </td>
              <td className="ver">{pkg.version || pkg.specifier || "—"}</td>
              <td>{pkg.ecosystem}</td>
              <td>{pkg.scope}</td>
              <td><span className={`pin ${pkg.pin_status}`}>{PIN_LABELS[pkg.pin_status] || pkg.pin_status}</span></td>
              <td className="ver">{pkg.line ?? "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
