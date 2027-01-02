# htm-syringe-pump

HTM (Henna Tattoo Machine) is a tabletop machine that draws natural henna on a person's hand. The user places a design on a picture of their hand, and the machine draws it while a camera checks the lines.

**Status, late Jan 1, 2027:** the machine is chosen, a CoreXY frame with a rolling hand cradle. The henna dispenser is a 5 mL syringe with no tap, chosen in simulation and waiting on a hand test. The box size is still being decided: the machine may need a smaller box, with the pump outside it. The old LK4 printer is no longer used. The CAD pack (version 3) is older than the syringe design. Cost is not decided: about $478 for the machine plus about $35 for the syringe unit, before tax and shipping. Nothing has been built. All results so far are simulated or calculated.

![Detailed 3D model of the chosen machine](context%2Bbenchmarks/images/detailed-design.png)

_Computer model from Dec 31, before the late Jan 1 frame and syringe changes. It has not been built._

A frame moves the nozzle over the hand. A cradle rolls the hand and the nozzle leans, so it can reach the curved sides. A motor pushes a syringe to feed the henna.

## Where to look

- [Current design](context%2Bbenchmarks/09-corexy-cradle-design.md): how it works, results, cost and unknowns
- [How the design and process changed](context%2Bbenchmarks/10-design-evolution.md): from gantry, to robot arm, to this
- [Syringe pump](context%2Bbenchmarks/08-current-design.md): sketch, photos and parts
- [Open questions and next steps](context%2Bbenchmarks/07-open-questions-and-next-steps.md)
- [Software plan](context%2Bbenchmarks/12-software-plan.md): a draft, awaiting review
- [Henna dispenser, chosen](context%2Bbenchmarks/dispenser-sim/direct-syringe/README.md): the 5 mL syringe with no tap
- [Henna dispenser, round 3](context%2Bbenchmarks/dispenser-sim/v3/DESIGNS.md): replaced late Jan 1, kept as a record
- [Smaller box idea](context%2Bbenchmarks/10-design-evolution.md#7-a-smaller-box-being-decided): a Bowden layout, not confirmed
- [CAD pack](context%2Bbenchmarks/cad-pack/README.md): version 3 drawings and part models
- [How to rerun the simulations](context%2Bbenchmarks/11-how-to-run-the-simulations.md): dispenser and machine studies, with setup and checks
- [Project phases](phases/README.md): what the project looked like at each stage
- [Purpose and file index](context%2Bbenchmarks/purpose.md): all project notes
- [Build logs](Build%20Logs/Day-work/): [day 1](Build%20Logs/Day-work/day1.md), [day 2](Build%20Logs/Day-work/day2.md), [day 3](Build%20Logs/Day-work/day3.md), [day 4](Build%20Logs/Day-work/day4.md)
