# Sourced by build_data.sh. Two data generations at once delete each other's temporary files, so the second waits.
#
# hold_lock <file>: take an exclusive lock on <file>, waiting for another holder. It is held until this shell and the processes it
# started have ended, so a killed run leaves nothing to clean up. Sets LOCK_WAITED to yes or no. (perl's flock: macOS has no
# `flock` command.)
hold_lock() {
  exec 9>"$1"
  local status=0
  perl -MFcntl=:flock -e 'open(my $lock, ">&=", 9) or die "lock: $!\n";
    flock($lock, LOCK_EX | LOCK_NB) and exit 0;
    print STDERR "Another data generation is running: waiting for it.\n";
    flock($lock, LOCK_EX) or die "lock: $!\n";
    exit 3;' || status=$?
  case "$status" in
    0) LOCK_WAITED=no ;;
    3) LOCK_WAITED=yes ;;
    *) return "$status" ;;
  esac
}
