
import threading

stop_speaking = False


def interrupt():

    global stop_speaking
    stop_speaking = True


def reset():

    global stop_speaking
    stop_speaking = False


def stopped():

    return stop_speaking

