PROGRAM TrayIndicator
VAR
    LeftPart  AT %IX0.0 : BOOL;
    RightPart AT %IX0.1 : BOOL;
    FullLamp  AT %QX0.0 : BOOL;
END_VAR

IF LeftPart AND RightPart THEN
    FullLamp := TRUE;
ELSE
    FullLamp := FALSE;
END_IF;
END_PROGRAM
