/** The two slanted bars of a section stinger. Decorative; hidden unless FULL mode (globals.css).
 *  Put it first inside a section that carries `data-stinger="NN Label"`. */
export function StingerBand() {
  return (
    <div aria-hidden="true" className="stinger">
      <i />
      <i />
    </div>
  );
}
