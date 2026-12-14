package money

import "testing"

func TestString(t *testing.T) {
	for in, want := range map[Amount]string{0: "0.00", 5: "0.05", 1200: "12.00", -250: "-2.50"} {
		if got := in.String(); got != want {
			t.Errorf("%d: got %s want %s", in, got, want)
		}
	}
}
