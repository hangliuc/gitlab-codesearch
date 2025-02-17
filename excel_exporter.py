from openpyxl import Workbook, load_workbook
import os
from logger import Logger

logger = Logger(name="ExcelExporter")

def write_excel_data(result, project_details, keyword, file_name):
    logger.info(f"Writing data to Excel file: {file_name}")
    if os.path.exists(file_name):
        wb = load_workbook(file_name)
        ws = wb.active
        logger.info(f"File {file_name} exists. Loading existing workbook.")
    else:
        wb = Workbook()
        ws = wb.active
        ws.append(["关键字", "项目ID", "项目名称", "项目地址", "文件名称","代码具体地址", "具体信息"])
        logger.info(f"File {file_name} does not exist. Creating a new workbook.")

    ws.append([keyword, result['project_id'], project_details['path'], project_details['web_url'], result['path'],
               f"{project_details['web_url']}/-/blob/master/{result['path']}#L{result['startline'] + 2}",
                result['data']])
    
    wb.save(file_name)
    logger.info(f"Data successfully written to {file_name}.")