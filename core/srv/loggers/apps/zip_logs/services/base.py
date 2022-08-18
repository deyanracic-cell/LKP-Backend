import abc


class ZipLogsService(abc.ABC):

    @abc.abstractmethod
    def run(self, *args, **kwargs):
        pass
