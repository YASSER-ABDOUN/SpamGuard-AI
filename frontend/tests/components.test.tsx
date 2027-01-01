import { it, expect, afterEach } from "vitest";
import { cleanup, render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { Badge, Pager, Context, defaults } from "../src/ui";
import { csv } from "../src/services";
import Detector from "../src/pages/Detector";
import About from "../src/pages/About";

afterEach(cleanup);
it("neutralizes formulas and escapes CSV delimiters and quotes", () => {
  expect(csv([{ sms: '  =a,b"c' }])).toBe('"sms"\r\n"\'  =a,b""c"');
  expect(csv([{ sms: "@SUM(A1)" }])).toContain("'@");
});
it("renders the actual label", () => {
  render(<Badge label="ham" />);
  expect(screen.getByText("HAM")).toBeDefined();
});
it("updates counts and clears input, disables inference without a model", () => {
  render(
    <MemoryRouter>
      <Detector />
    </MemoryRouter>,
  );
  const field = screen.getByRole("textbox") as HTMLTextAreaElement;
  fireEvent.change(field, { target: { value: "Hi friend" } });
  expect(screen.getByText(/2 words/)).toBeDefined();
  expect(
    (screen.getByText("Analyze message") as HTMLButtonElement).disabled,
  ).toBe(true);
  fireEvent.click(screen.getByText("Clear"));
  expect(field.value).toBe("");
});
it("paginates ten rows at a time", () => {
  let next = 1;
  render(<Pager total={11} page={1} set={(v) => (next = v)} />);
  fireEvent.click(screen.getByLabelText("Next"));
  expect(next).toBe(2);
});
it("French UI does not imply a French model", () => {
  render(
    <Context.Provider
      value={{
        t: (_, fr) => fr,
        prefs: defaults,
        run: async (f) => {
          await f();
        },
        reload: () => {},
        notify: () => {},
        save: async () => {},
        admin: async () => "",
      }}
    >
      <About />
    </Context.Provider>,
  );
  expect(screen.getByText(/Aucun modèle/)).toBeDefined();
});
