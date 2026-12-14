// Package money holds the amount type. Amounts are integers in minor units (cents); see docs/decisions/0001.
package money

import "fmt"

// Amount is a sum of money in minor units.
type Amount int64

// Mul returns the amount multiplied by n.
func (a Amount) Mul(n int) Amount { return a * Amount(n) }

// String formats the amount as units.cents.
func (a Amount) String() string {
	sign := ""
	if a < 0 {
		sign, a = "-", -a
	}
	return fmt.Sprintf("%s%d.%02d", sign, a/100, a%100)
}
