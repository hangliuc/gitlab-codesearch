class Logger:
    def __init__(self, name):
        import logging
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)

        info_handler = logging.FileHandler('search_info.log')
        info_handler.setLevel(logging.INFO)
        info_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        info_handler.setFormatter(info_formatter)

        error_handler = logging.FileHandler('search_error.log')
        error_handler.setLevel(logging.ERROR)
        error_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        error_handler.setFormatter(error_formatter)

        self.logger.addHandler(info_handler)
        self.logger.addHandler(error_handler)

    def info(self, message):
        self.logger.info(message)

    def error(self, message):
        self.logger.error(message)

    def debug(self, message):
        self.logger.debug(message)