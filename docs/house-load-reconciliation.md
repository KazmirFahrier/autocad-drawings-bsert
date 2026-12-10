# Normal supply and generator load reconciliation

E-601 assigns a separate MSB-1 normal feeder to each of ATS-E, ATS-L and ATS-O. E-602 shows their alternate sources. ATS-FA retains its dedicated line side normal source. The service plan identifies the normal sources at the transfer devices. Switch ratings on the diagrams are device ratings. Final feeder protection requires equipment data.

## Normal demand

The ten source allowances below come from Supplementary Table 3. This drawing revision interprets the two equal DHW modules as independently supplied and transfers one module through OP-1. For the conceptual normal allocation it divides the source's 80 kVA in the same proportions as its two 30 kW modules and 20 kW resistance backup. Confirm individual module kVA and controls with the plant supplier.

| Load group | Normal service allowance, kVA | Normal supply allocation |
|---|---:|---|
| Domestic hot water | 80.0 | HP-1 supplies the second module and resistance backup (50.0). OP-1 through ATS-O supplies one module (30.0). |
| Garage and cellar exhaust | 8.0 | HP-1 |
| Amenity and community room | 6.0 | HP-1 |
| Cellar and service room lighting | 2.1 | HP-1 for normal lighting. Egress lighting is carried in the separate common and egress allowance. |
| Corridor ventilation and makeup air | 18.0 | OP-1 supplies the selected corridor ERV. HP-1 supplies the remaining equipment. |
| Domestic booster | 14.5 | OP-1 supplies the lead pump. HP-1 supplies the companion pump. The source allows one running pump at service level. Verify the duty interlock and size each feeder for its applicable duty. |
| Common and egress lighting | 7.5 | EP-1 supplies egress illumination and exit signs. SP-1 supplies designated lift lobby lighting. HP-1 supplies remaining normal lighting. |
| Security, IT, controls and cooling | 4.0 | OP-1 supplies selected IT circuits. SP-1 supplies designated lift machine cooling. HP-1 supplies the balance. |
| Common receptacles | 6.0 | OP-1 supplies selected receptacles. HP-1 supplies the balance. |
| Sump and sewage ejector | 3.0 | OP-1 supplies the sewage ejector. HP-1 supplies the sump. |

The normal allowances reconcile to 66.1 kVA assigned to HP-1, 30.0 kVA assigned to OP-1, and 53.0 kVA in six shared groups. The combined 149.1 kVA enters the service calculation once. HP-1 also supplies the portions identified above within the shared groups. The supplement does not give their individual normal demands. Its former 414 A figure cannot establish HP-1 current under the revised topology. Final panel demand, phase balance and feeder sizing require circuit schedules and equipment nameplates.

## Other common loads

The 50.3 kVA two lift service allowance includes the accessible lift supplied via ATS-L and SP-1 and the other lift supplied directly from MSB-1. The 24.0 kVA EV charging allowance is supplied from MSB-1. The 3.0 kVA fire alarm allowance uses the separate fire alarm transfer path. Together with 149.1 kVA these reproduce the manuscript's 226.4 kVA common service allowance. The separate fire pump service stays outside this sum.

E-602 lists generator operating kW. In particular, its 53.8 kW optional group includes reduced plant operation. Those values neither determine the circuit by circuit normal kVA splits nor add a second set of loads to the normal service. The manuscript does not itemize normal demand for every emergency accessory, including voice communications and elevator car auxiliaries. Verify their inclusion within the source allowances before using them for final sizing.
