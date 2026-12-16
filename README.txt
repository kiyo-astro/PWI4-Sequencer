#-----------------------------------------------------------------------------------------------#
# PWI4 Sequencer for SSDL BULL's-eye VER 2.1.0 BUILD 2026121621001                              #
# Copyright 2026 Kiyoaki Okudaira * Kyushu University / IAU-CPS SatHub                          #
#-----------------------------------------------------------------------------------------------#

#-----------------------------------------------------------------------------------------------#
# HISTORY                                                                                       #
#-----------------------------------------------------------------------------------------------#
# coding 2025.07.08: 1st coding (ver 1.0.0)                                                     #
# bugfix 2025.07.10: File not found error when failed to solve at SharpCap (ver 1.0.1)          #
# update 2025.07.19: Shut down sequence and altitude limitation supported (ver 1.0.2)           #
# bugfix 2025.07.21: Syntax error display when unsupported sequence is included (ver 1.0.3)     #
# bugfix 2025.07.29: Unabale to delete cash files bug fixed (ver 1.0.4)                         #
# bugfix 2026.03.23: Sequence file encoding type error fixed (ver 1.0.5)                        #
# bugfix 2026.04.07: Syntax error when receiving negative DEC value fixed (ver 1.0.6)           #
# update 2026.04.28: GUI support and sequence file editor (ver 2.0.0)                           #
# update 2026.05.04: Internal update function (ver 2.0.1)                                       #
# bugfix 2026.05.10: Support celestrak.org orbital elements format changes (ver 2.0.2)          #
# update 2026.06.18: Support TRACKSAT FROM=ALT=deg trigger (ver 2.0.3)                          #
# update 2026.07.21: Modify SPICE kernel overflow error when using altitude trigger (ver 2.0.4) #
# update 2026.12.16: SharpCap link: SHARPCAP blocks, profiles, automatic plate solve (ver 2.1.0) #
#-----------------------------------------------------------------------------------------------#

#-----------------------------------------------------------------------------------------------#
# SHARPCAP LINK                                                                                 #
#-----------------------------------------------------------------------------------------------#
# Off until it is set up. With the link off everything works as in ver 2.0.4.                   #
#                                                                                               #
# SET UP                                                                                        #
#  1. Run the bridge script (sharpcap_bridge.py, 0.8.1 or later) in SharpCap.                   #
#  2. SharpCap on another PC: allow this PC in the Bridge window of SharpCap, copy the token.   #
#  3. Here: menu PWI4 Sequencer > SharpCap link... , Test connection, Save.                     #
#                                                                                               #
# COMMANDS (written as at telescope.ssdlab.info)                                                #
#  SHARPCAP [FROM=...] [TO=...]     Steps of SharpCap's own sequencer, one per line, up to      #
#      ...                          END SHARPCAP. The next command waits until they are done.   #
#  END SHARPCAP                     FROM: ASAP / ENTER / time / ALT=deg  TO: time / ALT=deg     #
#  SCLOADPROFILE "name"             Load a capture profile of the open camera.                  #
#  SCSOLVEANDSYNC [CONFIRM=YES|NO] [ONFAIL=ASK|SKIP|STOP]                                       #
#                                   Plate solve in SharpCap and add the point to the model.     #
#                                                                                               #
#  TO=ALT=deg ends SharpCap's steps when the telescope goes below that altitude.                #
#  "Stop runner" also stops the steps or the plate solve this program began in SharpCap.        #
#  MOUNT GOTO and MOUNT SOLVEANDSYNC inside a block are carried out by PWI4 Sequencer.          #
#  To capture while tracking a satellite, see example/sharpcap_sequence.pws.                    #
#-----------------------------------------------------------------------------------------------#

#-----------------------------------------------------------------------------------------------#
# SUPPORT                                                                                       #
#-----------------------------------------------------------------------------------------------#
# Kiyoaki Okudaira - Kyushu University Hanada Lab / IAU-CPS SatHub                              #
# kiyoaki[at]uw.edu / okudaira.kiyoaki.528[at]s.kyushu-u.ac.jp                                  #
#-----------------------------------------------------------------------------------------------#